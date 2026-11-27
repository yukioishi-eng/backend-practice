from order_system.order_system_v5 import Order, OrderStatus, OrderId, User, Product

class PayOrderUseCase:
    def __init__(self, user_repo, product_repo, order_repo, dispatcher):
       self._user_repo = user_repo
       self._product_repo = product_repo
       self._order_repo = order_repo
       self._dispatcher = dispatcher

    def execute(self, order_id: int) -> Order:
        order = self._order_repo.get(OrderId(order_id))
        user = self._user_repo.get(order.user_id)
        product = self._product_repo.get(order.product_id)

        price = order.calculate_price(product.price)

        user.pay(price)
        product.decrease_stock()

        self._user_repo.save(user)
        self._product_repo.save(product)
        order.mark_as_paid(price)

        self._order_repo.save(order)
        self._dispatcher.dispatch(order.events)
        order.clear_events()

        return order