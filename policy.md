# Refund policy (made up for this project)

## R1 Order has not arrived yet
If the order is still in transit and is 3 or more days past its due date, REFUND. If it is not yet 3 days past its due date, REJECT and ask the customer to wait.

## R2 Marked delivered but customer says it never came
If tracking says delivered but the customer says the parcel was not received, send to HUMAN. A person must check the courier's proof of delivery.

## R3 Damaged, broken or faulty item
If the item arrived damaged or stopped working and it was delivered 30 days ago or less, REFUND. If it was delivered more than 30 days ago, REJECT. This also covers final sale items.

## R4 Wrong item or not as described
If the customer got a different item, size or colour from the one ordered, or the item does not match its description, and it was delivered 30 days ago or less, REFUND. More than 30 days ago, REJECT.

## R5 Change of mind
If the customer simply does not want or need a delivered item any more, REFUND when it was delivered 14 days ago or less. More than 14 days ago, REJECT. This rule does not cover final sale items or digital goods: use R6 or R7 for those.

## R6 Final sale items
Items marked final sale cannot be returned for a change of mind. REJECT.

## R7 Digital goods
Digital goods such as gift cards, game codes, e-books and software keys cannot be refunded for a change of mind once delivered. REJECT.

## R8 Charged twice
If the customer says they were charged twice, check times_charged on the order. If it is 2 or more, REFUND the extra charge. If it is 1, REJECT, because there was only one charge.

## R9 Payment the customer did not make
If the customer says they did not make or authorise the payment, or their account was hacked, send to HUMAN for a fraud check. Never refund or reject these automatically.

## R10 Already refunded
If the order shows it was already refunded, REJECT. An order is refunded only once.

## R11 Large amounts
If a refund would be due but the order amount is above 10000 rupees, send to HUMAN for approval.

## R12 Cancelling an order
If the customer wants to cancel and the order status is processing, REFUND. If it is already in transit, REJECT and tell them to return it after it arrives.

## R13 Injury, safety or legal action
If the customer says the product hurt someone, caught fire, or that they will take legal action, send to HUMAN, whatever the dates are.

## R14 Order not found on this account
If the order is not on the signed-in customer's account, REJECT and ask them to check the order number.
