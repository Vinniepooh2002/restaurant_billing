def calculate_subtotal(items):
    return sum(item['price'] * item['quantity'] for item in items)

def calculate_gst(subtotal, gst_rate):
    return subtotal * (gst_rate / 100)

def calculate_discount(subtotal, discount_rate):
    return subtotal * (discount_rate / 100)

def calculate_total(subtotal, gst, discount):
    return subtotal + gst - discount
