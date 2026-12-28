"""订单与库存统计，输入均为模拟数据。"""
orders = [
    {"customer": "小林", "amount": 80, "status": "paid"},
    {"customer": "小周", "amount": 200, "status": "paid"},
    {"customer": "小林", "amount": 900, "status": "cancelled"},
    {"customer": "小陈", "amount": 150, "status": "paid"},
    {"customer": "小林", "amount": 40, "status": "paid"},
    {"customer": "小唐", "amount": 600, "status": "cancelled"},
    {"customer": "小陈", "amount": 100, "status": "paid"},
]

products = [
    {"name": "手机", "price": 3000, "stock": 10},
    {"name": "电脑", "price": 6000, "stock": 5},
    {"name": "耳机", "price": 200, "stock": 20},
    {"name": "键盘", "price": 300, "stock": 0},
]


def filter_paid_orders(items):
    filters_paid_orders = []
    for item in items:
        if item['status'] == 'paid':
            filters_paid_orders.append(item)
    return filters_paid_orders


def calculate_customer_totals(paid_orders):
    calculates_customer_totals = {}
    for sums in paid_orders:
        customer = sums['customer']
        amount = sums['amount']
        calculates_customer_totals[customer] = calculates_customer_totals.get(customer, 0) + amount
    return calculates_customer_totals


def get_sort(order_list):
    return order_list[1]


def order(datas):
    order_lists = list(datas.items())
    descending_order = sorted(order_lists, key=get_sort, reverse=True)
    return descending_order


def analyze_inventory(items):
    total_name = []
    stock_name = []
    high_price = []
    total_stock = 0
    total_price = 0
    for item in items:
        stocks = item.get('stock', 0)
        total_name.append(item['name'])
        if stocks > 0:
            stock_name.append(item['name'])
        if item['price'] > 1000:
            high_price.append(item['name'])
        total_stock += stocks
        total_price += item['price'] * stocks
    result = {'全部商品': total_name, '有货商品': stock_name, '高价商品': high_price, '总库存': total_stock, '总货值': total_price}
    return result
