# Day 8 FastMCP Manual Checks

| Input | Expected MCP Tool | Expected Behavior |
|---|---|---|
| `Where is my order ORD-001?` | `get_order_status` | Return status and ETA |
| `Cancel my order ORD-002` | `cancel_order` | Confirm cancellation |
| `Is PRD-102 available?` | `check_stock` | Return stock count |
| `Where is my order ORD-FAKE99?` | `get_order_status` | Clear not-found message |
| `Where is my order ORD-TIMEOUT?` | `get_order_status` | Timeout fallback message |
