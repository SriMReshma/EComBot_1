# Day 3-4 Manual Support Agent Checks

| Input | Expected Tool | Expected Behavior | Observed |
|---|---|---|---|
| `Hi, my name is Priya.` | none | Store `customer_name` in session | Pass |
| `Where is my order ORD-001?` | `get_order_status` | Return structured status, ETA, carrier/order detail | Pass |
| `What about ORD-002?` | `get_order_status` | Reuse stored customer name and update last order | Pass |
| `Track order XYZ-100` | none | Return invalid order format message | Pass |
| `Show me PRD-101` | `lookup_product` | Return product name, price, stock | Pass |

