# cart/views.py - 修正版
import json
import logging
from decimal import Decimal

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from eshop.models import BeanItem, CoffeeItem
from eshop.models.option_definitions import (
    BEAN_OPTION_GROUPS,
    bean_option_display_value,
)
from eshop.view_utils import handle_cart_error

from .cart import Cart

logger = logging.getLogger(__name__)


@require_GET
def cart_detail(request):
    """購物車詳情頁面 - 直接重定向到訂單確認頁面"""
    try:
        cart = Cart(request)

        if len(cart) == 0:
            messages.warning(request, "購物車是空的，請先選購商品")
            return redirect("coffee_menu")

        # 保存購物車數據到 session
        request.session["pending_order"] = {
            "items": cart.cart,
            "total_price": str(cart.get_total_price()),
            "cart_item_count": len(cart),
        }

        # 清除快速訂單數據
        if "quick_order_data" in request.session:
            del request.session["quick_order_data"]

        request.session.modified = True

        return redirect("eshop:order_confirm")

    except Exception as e:
        logger.error(f"購物車詳情錯誤: {str(e)}")
        return handle_cart_error(request, e)


@require_POST
def add_to_cart(request, product_id, product_type):
    """添加商品到購物車 - 修正版"""
    try:
        # 清除快速訂單數據（如果存在）
        if "quick_order_data" in request.session:
            del request.session["quick_order_data"]
            request.session.modified = True

        # 獲取商品
        if product_type == "coffee":
            product = get_object_or_404(CoffeeItem, id=product_id)
            options = {
                # 杯量/濃度/奶量已移入自訂選項組（option_cup_level/option_strength_level/option_milk_level）
            }
            # 自訂選項組（2026-08-15）：依該咖啡的選項組排序收集（順序影響各顯示端）
            from eshop.models.option_definitions import (
                OPTION_GROUPS,
                sort_option_keys_for_coffee,
            )

            group_keys = [
                g["key"]
                for g in OPTION_GROUPS
                if getattr(product, f"option_{g['key']}", False)
            ]
            extra_options = {}
            for key in sort_option_keys_for_coffee(product, group_keys):
                val = (request.POST.get(f"option_{key}", "") or "").strip()
                if val:
                    extra_options[key] = val
            if extra_options:
                options["extra_options"] = extra_options
        elif product_type == "bean":
            product = get_object_or_404(BeanItem, id=product_id)
            # 咖啡豆自訂選項組（2026-09-21）：與咖啡同一套收集邏輯。
            # 只收「客人可選」的組（唯讀組如產地／烘焙度不進購物車），並依該豆排序收集。
            from eshop.models.option_definitions import (
                BEAN_OPTION_GROUPS,
                sort_option_keys_for_bean,
            )

            selectable_keys = [
                g["key"] for g in BEAN_OPTION_GROUPS if g.get("customer_selectable")
            ]
            extra_options = {}
            for key in sort_option_keys_for_bean(product, selectable_keys):
                # 新表單送 option_<key>；相容舊表單的裸 key（例：grinding_level）
                val = (request.POST.get(f"option_{key}", "") or "").strip()
                if not val:
                    val = (request.POST.get(key, "") or "").strip()
                if val:
                    extra_options[key] = val

            options = {"weight": request.POST.get("weight", "200g")}
            # 研磨：沿用既有購物車欄位（舊訂單與各顯示端零改動）。
            # 該豆未啟用研磨組時不寫入，避免詳情頁沒顯示卻出現在購物車/訂單上。
            grinding = extra_options.get("grinding_level") or (
                request.POST.get("grinding_level", "") or ""
            ).strip()
            if not grinding and getattr(product, "option_grinding_level", False):
                grinding = product.grinding_level or "Non"
            if grinding:
                options["grinding_level"] = grinding
            if extra_options:
                options["extra_options"] = extra_options
        else:
            return JsonResponse({"success": False, "message": "無效的商品類型"})

        # 獲取數量
        try:
            quantity = int(request.POST.get("quantity", 1))
            if quantity < 1:
                quantity = 1
        except (ValueError, TypeError):
            quantity = 1

        cart = Cart(request)
        cart.add(product, product_type, quantity, **options)

        # 計算單價
        if product_type == "bean" and "weight" in options:
            unit_price = product.get_price(options["weight"])
        else:
            unit_price = product.price

        return JsonResponse(
            {
                "success": True,
                "cart_count": len(cart),
                "cart_total_price": format_price(cart.get_total_price()),
                "product_name": product.name,
                "product_price": format_price(unit_price),
                "quantity": quantity,
                "image_url": product.image.url if product.image else "",
            }
        )

    except Exception as e:
        logger.error(f"添加到購物車錯誤: {str(e)}")
        return handle_cart_error(request, e)


def remove_from_cart(request, item_key):
    """從購物車移除商品 - 允許GET請求"""
    try:
        # 清除快速訂單數據（如果存在）
        if "quick_order_data" in request.session:
            del request.session["quick_order_data"]
            request.session.modified = True

        cart = Cart(request)
        cart.remove(item_key)

        # 如果購物車為空，清除 pending_order
        if len(cart) == 0 and "pending_order" in request.session:
            del request.session["pending_order"]
            request.session.modified = True

        messages.success(request, "商品已從購物車移除")
        return redirect("cart:cart_detail")

    except Exception as e:
        logger.error(f"移除購物車商品錯誤: {str(e)}")
        messages.error(request, "移除商品時發生錯誤")
        return redirect("cart:cart_detail")


@require_POST
def update_cart(request):
    """更新購物車商品數量"""
    try:
        data = json.loads(request.body)
        item_key = data.get("item_key")
        quantity = int(data.get("quantity", 1))

        # 驗證數量
        if quantity < 1:
            quantity = 1

        cart = Cart(request)
        cart.update(item_key, quantity)

        # 計算該項目的總價
        item_total = Decimal("0")
        if item_key in cart.cart:
            item_data = cart.cart[item_key]
            try:
                price_str = item_data.get("price", "0")
                if isinstance(price_str, str):
                    price_str = price_str.replace("$", "").strip()
                price = Decimal(str(price_str))
                item_total = price * quantity
            except:
                item_total = Decimal("0")

        # 返回格式化的價格（不帶$符號）
        return JsonResponse(
            {
                "success": True,
                "item_total_price": format_price(item_total),  # 不帶$符號
                "cart_total_price": format_price(cart.get_total_price()),  # 不帶$符號
                "cart_total_items": len(cart),
            }
        )

    except Exception as e:
        logger.error(f"更新購物車錯誤: {str(e)}")
        from eshop.view_utils import OrderErrorHandler

        return OrderErrorHandler.handle_json_error(
            str(e), status=400, error_type="cart"
        )


@require_POST
def clear_cart(request):
    """清空購物車"""
    try:
        cart = Cart(request)
        cart.clear()
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"success": True, "message": "購物車已清空"})
        messages.success(request, "購物車已清空")
        return redirect("cart:cart_detail")
    except Exception as e:
        logger.error(f"清空購物車錯誤: {str(e)}")
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse(
                {"success": False, "message": "清空購物車時發生錯誤"}, status=500
            )
        messages.error(request, "清空購物車時發生錯誤")
        return redirect("cart:cart_detail")


@require_GET
def checkout_page(request):
    """一頁式結帳頁面"""
    try:
        cart = Cart(request)

        if len(cart) == 0:
            messages.warning(request, "購物車是空的，請先選購商品")
            return redirect("coffee_menu")

        context = {
            "cart": cart,
        }
        return render(request, "cart/checkout.html", context)

    except Exception as e:
        logger.error(f"結帳頁面錯誤: {str(e)}")
        messages.error(request, "載入結帳頁面時發生錯誤")
        return redirect("cart:cart_detail")


@require_POST
def create_order(request):
    """從購物車創建訂單"""
    try:
        cart = Cart(request)

        if len(cart) == 0:
            messages.error(request, "購物車為空")
            return redirect("cart:cart_detail")

        # 保存購物車數據到會話
        request.session["pending_order"] = {
            "items": cart.cart,
            "total_price": str(cart.get_total_price()),
            "cart_item_count": len(cart),
        }

        # 清除快速訂單數據
        if "quick_order_data" in request.session:
            del request.session["quick_order_data"]

        request.session.modified = True

        return redirect("eshop:order_confirm")

    except Exception as e:
        logger.error(f"創建訂單錯誤: {str(e)}")
        from eshop.view_utils import handle_order_error

        return handle_order_error(request, e, "cart:cart_detail", "cart")


@require_POST
def create_order_ajax(request):
    """一頁式結帳 AJAX 提交 - 創建訂單"""
    try:
        cart = Cart(request)

        if len(cart) == 0:
            return JsonResponse({"success": False, "message": "購物車為空"})

        # 從 POST 數據獲取聯絡資訊
        customer_name = request.POST.get("customer_name", "").strip()
        customer_phone = request.POST.get("customer_phone", "").strip()
        customer_email = request.POST.get("customer_email", "").strip()
        payment_method = request.POST.get("payment_method", "")
        pickup_time = request.POST.get("pickup_time", "10")
        coupon_code = request.POST.get("coupon_code", "").strip()

        # 驗證必填欄位
        if not customer_name:
            return JsonResponse({"success": False, "message": "請填寫姓名"})
        if not customer_phone:
            return JsonResponse({"success": False, "message": "請填寫電話號碼"})
        if not payment_method:
            return JsonResponse({"success": False, "message": "請選擇支付方式"})

        # 保存到會話供後續使用
        request.session["pending_order"] = {
            "items": cart.cart,
            "total_price": str(cart.get_total_price()),
            "cart_item_count": len(cart),
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "customer_email": customer_email,
            "payment_method": payment_method,
            "pickup_time": pickup_time,
            "coupon_code": coupon_code,
        }

        if "quick_order_data" in request.session:
            del request.session["quick_order_data"]

        request.session.modified = True

        # 根據支付方式決定跳轉
        if payment_method in ("paypal", "alipay"):
            # 需要支付跳轉
            return JsonResponse(
                {
                    "success": True,
                    "redirect_url": f"/order/create/?payment={payment_method}",
                    "order_id": None,
                }
            )
        else:
            # FPS / 現金 - 直接創建訂單
            return JsonResponse(
                {
                    "success": True,
                    "redirect_url": f"/order/create/?payment={payment_method}",
                    "order_id": None,
                }
            )

    except Exception as e:
        logger.error(f"AJAX 創建訂單錯誤: {str(e)}")
        return JsonResponse({"success": False, "message": "系統錯誤，請稍後再試"})


@require_GET
def cart_count(request):
    """獲取購物車商品數量及詳情（API）- 供滑出購物車使用"""
    try:
        cart = Cart(request)
        items = []
        for item in cart:
            extra_opts = item.get("extra_options") or {}
            # 自訂選項中文（2026-08-15）：供滑出購物車顯示，依各商品排序
            from eshop.models import CoffeeItem, OrderModel
            from eshop.models.option_definitions import (
                get_option_icon,
                get_option_label,
                sort_option_keys_for_bean,
                sort_option_keys_for_coffee,
            )

            coffee = None
            bean = None
            if item.get("type") == "coffee" and item.get("item_id"):
                try:
                    coffee = CoffeeItem.objects.get(
                        id=int(str(item["item_id"]).split("_")[1])
                    )
                except (CoffeeItem.DoesNotExist, ValueError, IndexError):
                    coffee = None
            elif item.get("type") == "bean" and item.get("item_id"):
                # 咖啡豆自訂選項組（2026-09-21）：依該豆的 Admin 排序
                try:
                    bean = BeanItem.objects.get(
                        id=int(str(item["item_id"]).split("_")[1])
                    )
                except (BeanItem.DoesNotExist, ValueError, IndexError):
                    bean = None
            ordered_keys = (
                sort_option_keys_for_bean(bean, list(extra_opts.keys()))
                if bean is not None
                else sort_option_keys_for_coffee(coffee, list(extra_opts.keys()))
            )

            items.append(
                {
                    "item_id": item["item_id"],
                    "name": item["name"],
                    "type": item["type"],
                    "quantity": item["quantity"],
                    "price": item["price"],
                    "total_price": item["total_price"],
                    "image": item["image"],
                    "cup_level": item.get("cup_level"),
                    "milk_level": item.get("milk_level"),
                    "strength_level": item.get("strength_level"),
                    "grinding_level": item.get("grinding_level"),
                    "weight": item.get("weight"),
                    "extra_options": extra_opts,
                    "extra_options_cn": {
                        k: OrderModel.translate_option(k, extra_opts[k])
                        for k in ordered_keys
                    },
                    # 2026-09-21：選項圖示／中文標籤（滑出購物車與員工端共用，前端不再各自硬寫）
                    "extra_options_icons": {k: get_option_icon(k) for k in ordered_keys},
                    "extra_options_labels": {k: get_option_label(k) for k in ordered_keys},
                }
            )
        return JsonResponse(
            {
                "success": True,
                "count": len(cart),
                "cart_total_items": len(cart),
                "cart_total_price": format_price(cart.get_total_price()),
                "items": items,
            }
        )
    except Exception as e:
        logger.error(f"獲取購物車數量錯誤: {str(e)}")
        return JsonResponse({"success": False, "count": 0, "items": []})


def format_price(value):
    """格式化價格 - 確保返回純數字字符串"""
    try:
        if isinstance(value, Decimal):
            decimal_value = value
        elif isinstance(value, (int, float)):
            decimal_value = Decimal(str(value))
        else:
            # 嘗試轉換字符串
            value_str = str(value).replace("$", "").strip()
            decimal_value = Decimal(value_str)

        # 格式化為整數（如果沒有小數部分）
        if decimal_value == decimal_value.to_integral():
            return str(int(decimal_value))
        else:
            # 保留兩位小數，移除尾隨的0
            formatted = str(decimal_value.quantize(Decimal("0.00")))
            return formatted.rstrip("0").rstrip(".")
    except:
        return "0"


# ===== 滑出購物車「推薦商品」 =====
# 2026-11-27：比照 WatchHouse 購物車推薦面板（.cart-recommendations）。
# 2026-11-27（使用者指示）：推薦改為「只推咖啡豆」，且卡片本身可兩段式直接加購
#   （第一段＝加入購物車文字鈕，第二段＝選重量 200g／500g ＋研磨）。
#   卡片不再顯示品類角標，故回傳資料不含 kind。
# 規則：
#   1. 只取 BeanItem（is_published=True）
#   2. 排除已在購物車內的豆（bean id）
#   3. 排序沿用豆單的 sort_order, id（與 BeanMenu 一致）
def _recommend_entry(bean):
    """把 BeanItem 轉成推薦卡片需要的欄位（含第二階段重量選項）"""
    # 咖啡豆以 200g 作為卡片顯示價（與購物車預設重量一致）
    price = bean.get_price("200g")

    origin_group = next((g for g in BEAN_OPTION_GROUPS if g["key"] == "origin"), None)
    origin = bean_option_display_value(bean, origin_group) if origin_group else ""

    # 第二階段研磨選項（2026-11-27 使用者指示）：
    #   沿用既有選項組定義（key 同 BeanItem.grinding_level），該豆未勾選研磨組就不回傳，
    #   避免客人選了卻在購物車／訂單看得到「該豆沒有的研磨」。
    grinding_group = next(
        (g for g in BEAN_OPTION_GROUPS if g["key"] == "grinding_level"), None
    )
    grinds = []
    grind_default = ""
    if grinding_group and getattr(bean, "option_grinding_level", False):
        grinds = [
            {"value": value, "label": label}
            for value, label, *_ in grinding_group["choices"]
        ]
        grind_default = bean.grinding_level or grinding_group.get("default", "")

    # 第二階段重量選項：500g 未定價（0）時不列出，避免出現 $0
    weights = [
        {
            "value": "200g",
            "label": "200g",
            "price": format_price(bean.get_price("200g")),
        }
    ]
    if bean.price_500g and bean.price_500g > 0:
        weights.append(
            {
                "value": "500g",
                "label": "500g",
                "price": format_price(bean.get_price("500g")),
            }
        )

    return {
        "type": "bean",
        "id": bean.id,
        "name": bean.name,
        "note": (bean.highlight or "").strip(),
        "flavor": (bean.flavor or "").strip(),
        "origin": origin,
        "price": format_price(price),
        "weights": weights,
        "grinds": grinds,
        "grind": grind_default,
        "image": bean.get_index_image(),
        "url": reverse("bean", args=[bean.id]),
    }


@require_GET
def cart_recommendations(request):
    """推薦咖啡豆 API（供 #bc-cart-reco 使用）

    Query params:
        limit: 回傳筆數，預設 4、夾在 2~6
    """
    try:
        cart = Cart(request)
        if len(cart) == 0:
            return JsonResponse({"success": True, "signature": "", "items": []})

        in_cart_bean_ids = set()
        for item in cart:
            if item.get("type") != "bean":
                continue
            try:
                in_cart_bean_ids.add(int(str(item["item_id"]).split("_")[1]))
            except (KeyError, ValueError, IndexError):
                continue

        try:
            limit = int(request.GET.get("limit", 4))
        except (TypeError, ValueError):
            limit = 4
        limit = max(2, min(6, limit))

        queryset = (
            BeanItem.objects.filter(is_published=True)
            .exclude(id__in=in_cart_bean_ids)
            .order_by("sort_order", "id")[:limit]
        )
        items = [_recommend_entry(bean) for bean in queryset]

        signature = f"bean:{','.join(str(i) for i in sorted(in_cart_bean_ids))}"

        return JsonResponse(
            {"success": True, "signature": f"{signature}#{limit}", "items": items}
        )
    except Exception as e:
        logger.error(f"取得推薦商品錯誤: {str(e)}")
        return JsonResponse({"success": False, "signature": "", "items": []})
