#!/usr/bin/env bash
#
# End-to-end API smoke test — exercises every endpoint with both roles.
# Run with:  docker compose exec web bash scripts/test_api.sh
#        or: make test-api  (if you add a Makefile target)
#
set -euo pipefail

BASE="http://localhost:8000/api/v1"
OP="Token op-token-dev"
CL="Token cl-token-dev"

pass=0
fail=0

# ── Helpers ───────────────────────────────────────────────────────────

call() {
  local label="$1" expect="$2" method="$3" url="$4" token="${5:-}" body="${6:-}"
  local args=(-s -o /tmp/resp_body -w '%{http_code}' -X "$method" "$url")
  [[ -n "$token" ]] && args+=(-H "Authorization: $token")
  [[ -n "$body" ]]  && args+=(-H "Content-Type: application/json" -d "$body")

  local code
  code=$(curl "${args[@]}")
  local resp
  resp=$(cat /tmp/resp_body)

  if [[ "$code" == "$expect" ]]; then
    printf "  ✅  %-55s %s\n" "$label" "$code"
    ((pass++))
  else
    printf "  ❌  %-55s got %s (expected %s)\n" "$label" "$code" "$expect"
    ((fail++))
  fi
  # Export for callers that need to parse the response
  LAST_CODE="$code"
  LAST_BODY="$resp"
}

section() {
  echo ""
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo "  $1"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
}

# ── 0. Auth boundaries ───────────────────────────────────────────────

section "AUTH — unauthenticated requests are rejected"

call "GET  /warehouse/products/ (no token)"    401 GET  "$BASE/warehouse/products/"
call "POST /warehouse/intake/   (no token)"    401 POST "$BASE/warehouse/intake/"
call "GET  /cart/               (no token)"    401 GET  "$BASE/cart/"
call "POST /orders/purchase/    (no token)"    401 POST "$BASE/orders/purchase/"
call "POST /finance/refund/     (no token)"    401 POST "$BASE/finance/refund/"

# ── 1. Role boundaries ──────────────────────────────────────────────

section "RBAC — operators cannot use client endpoints & vice-versa"

call "Client  → GET /warehouse/products/  (forbidden)"  403 GET  "$BASE/warehouse/products/"  "$CL"
call "Client  → GET /warehouse/locations/ (forbidden)"  403 GET  "$BASE/warehouse/locations/" "$CL"
call "Client  → POST /warehouse/intake/   (forbidden)"  403 POST "$BASE/warehouse/intake/"    "$CL"
call "Client  → POST /warehouse/move/     (forbidden)"  403 POST "$BASE/warehouse/move/"      "$CL"
call "Client  → POST /warehouse/dispose/  (forbidden)"  403 POST "$BASE/warehouse/dispose/"   "$CL"
call "Operator → GET  /cart/              (forbidden)"   403 GET  "$BASE/cart/"                 "$OP"
call "Operator → POST /cart/add/          (forbidden)"   403 POST "$BASE/cart/add/"             "$OP"
call "Operator → POST /orders/purchase/   (forbidden)"   403 POST "$BASE/orders/purchase/"      "$OP"
call "Operator → POST /finance/refund/    (forbidden)"   403 POST "$BASE/finance/refund/"       "$OP"

# ── 2. Operator: warehouse operations ────────────────────────────────

section "OPERATOR — list products, locations, stock"

call "List products"  200 GET "$BASE/warehouse/products/"  "$OP"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d)} products: {[p[\"name\"] for p in d]}')")"

call "List locations"  200 GET "$BASE/warehouse/locations/"  "$OP"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d)} locations: {[l[\"name\"] for l in d]}')")"

call "Stock at Storage A (location 2)"  200 GET "$BASE/warehouse/locations/2/stock/"  "$OP"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d)} items')")"

section "OPERATOR — intake a new Snack Pack into Storage A"

call "Intake Snack Pack → Storage A"  201 POST "$BASE/warehouse/intake/" "$OP" \
     '{"product_id": 3, "location_id": 2}'
NEW_ITEM=$(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "       → created stock item #$NEW_ITEM"

section "OPERATOR — move stock items to Website for sale"

# Move 2 Classics (items 1,2) and 1 Veggie (item 4) to Website (location 1)
call "Move item #1 (Classic) → Website"    200 POST "$BASE/warehouse/move/" "$OP" \
     '{"stock_item_id": 1, "to_location_id": 1}'
call "Move item #2 (Classic) → Website"    200 POST "$BASE/warehouse/move/" "$OP" \
     '{"stock_item_id": 2, "to_location_id": 1}'
call "Move item #4 (Veggie)  → Website"    200 POST "$BASE/warehouse/move/" "$OP" \
     '{"stock_item_id": 4, "to_location_id": 1}'

section "OPERATOR — move errors"

call "Move item #1 to same location (already on Website)"  400 POST "$BASE/warehouse/move/" "$OP" \
     '{"stock_item_id": 1, "to_location_id": 1}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Move non-existent item #9999"  400 POST "$BASE/warehouse/move/" "$OP" \
     '{"stock_item_id": 9999, "to_location_id": 1}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Move with missing fields"  400 POST "$BASE/warehouse/move/" "$OP" '{}'

section "OPERATOR — dispose stock"

call "Dispose item #$NEW_ITEM (Snack Pack)"  204 POST "$BASE/warehouse/dispose/" "$OP" \
     "{\"stock_item_id\": $NEW_ITEM}"

call "Dispose same item again (already gone)"  400 POST "$BASE/warehouse/dispose/" "$OP" \
     "{\"stock_item_id\": $NEW_ITEM}"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

# ── 3. Client: browse catalog ────────────────────────────────────────

section "CLIENT — browse catalog (Website stock)"

call "Browse catalog"  200 GET "$BASE/warehouse/catalog/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "
import sys,json
items=json.load(sys.stdin)
print(f'{len(items)} items available:')
for i in items:
    print(f'         stock #{i[\"id\"]} — {i[\"product\"][\"name\"]} @ \${i[\"product\"][\"price\"]}')
")"

# ── 4. Client: cart operations ───────────────────────────────────────

section "CLIENT — cart: add, view, remove"

call "View cart (empty)"  200 GET "$BASE/cart/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print('no active cart' if d['cart'] is None else d)")"

call "Add item #1 (Classic) to cart"  201 POST "$BASE/cart/add/" "$CL" \
     '{"stock_item_id": 1}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'cart #{d[\"cart\"][\"id\"]}, reserved item #{d[\"item\"][\"stock_item_id\"]}')")"

call "Add item #4 (Veggie) to cart"  201 POST "$BASE/cart/add/" "$CL" \
     '{"stock_item_id": 4}'

call "View cart (2 items)"  200 GET "$BASE/cart/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'cart #{d[\"cart\"][\"id\"]} with {len(d[\"items\"])} items')")"

section "CLIENT — cart errors"

call "Add same item #1 again (duplicate)"  400 POST "$BASE/cart/add/" "$CL" \
     '{"stock_item_id": 1}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Add non-existent item #9999"  400 POST "$BASE/cart/add/" "$CL" \
     '{"stock_item_id": 9999}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Remove item #4 from cart"  204 POST "$BASE/cart/remove/" "$CL" \
     '{"stock_item_id": 4}'

call "Remove item not in cart"  400 POST "$BASE/cart/remove/" "$CL" \
     '{"stock_item_id": 4}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

# Re-add item #4 for purchase
call "Re-add item #4 for checkout"  201 POST "$BASE/cart/add/" "$CL" \
     '{"stock_item_id": 4}'

# ── 5. Client: catalog reflects reservations ─────────────────────────

section "CLIENT — catalog excludes reserved items"

call "Browse catalog (items #1 and #4 reserved)"  200 GET "$BASE/warehouse/catalog/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "
import sys,json
items=json.load(sys.stdin)
print(f'{len(items)} items still available (reserved ones excluded):')
for i in items:
    print(f'         stock #{i[\"id\"]} — {i[\"product\"][\"name\"]}')
")"

# ── 6. Client: purchase ──────────────────────────────────────────────

section "CLIENT — checkout"

call "Purchase (checkout cart)"  201 POST "$BASE/orders/purchase/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "
import sys,json; d=json.load(sys.stdin)
p=d['purchase']
print(f'purchase #{p[\"id\"]} — total: \${p[\"total_amount\"]} — status: {p[\"status\"]}')
for i in d['items']:
    print(f'         item #{i[\"stock_item_id\"]} @ \${i[\"unit_price\"]}')
")"
PURCHASE_ID=$(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['purchase']['id'])")
FIRST_ITEM_ID=$(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['items'][0]['stock_item_id'])")

section "CLIENT — purchase errors"

call "Purchase again (no cart left)"  400 POST "$BASE/orders/purchase/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

section "CLIENT — list & view purchases"

call "List purchases"  200 GET "$BASE/orders/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d)} purchase(s)')")"

call "View purchase #$PURCHASE_ID"  200 GET "$BASE/orders/$PURCHASE_ID/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'purchase #{d[\"purchase\"][\"id\"]} with {len(d[\"items\"])} items')")"

call "View someone else's purchase #9999"  404 GET "$BASE/orders/9999/" "$CL"

# ── 7. Client: refund ───────────────────────────────────────────────

section "CLIENT — request refund"

call "Request refund for item #$FIRST_ITEM_ID in purchase #$PURCHASE_ID"  201 POST "$BASE/finance/refund/" "$CL" \
     "{\"purchase_id\": $PURCHASE_ID, \"stock_item_id\": $FIRST_ITEM_ID}"
echo "       → $(echo "$LAST_BODY" | python3 -c "
import sys,json; d=json.load(sys.stdin)
print(f'refund #{d[\"id\"]} — amount: \${d[\"amount\"]} — status: {d[\"status\"]}')
")"

section "CLIENT — refund errors"

call "Duplicate refund (same item)"  400 POST "$BASE/finance/refund/" "$CL" \
     "{\"purchase_id\": $PURCHASE_ID, \"stock_item_id\": $FIRST_ITEM_ID}"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Refund item not in purchase"  400 POST "$BASE/finance/refund/" "$CL" \
     "{\"purchase_id\": $PURCHASE_ID, \"stock_item_id\": 9999}"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

call "Refund for non-existent purchase"  400 POST "$BASE/finance/refund/" "$CL" \
     '{"purchase_id": 9999, "stock_item_id": 1}'
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin)['error'])")"

section "CLIENT — list refunds"

call "List refunds"  200 GET "$BASE/finance/refunds/" "$CL"
echo "       → $(echo "$LAST_BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d)} refund(s)')")"

# ── Summary ──────────────────────────────────────────────────────────

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
printf "  RESULTS: %d passed, %d failed\n" "$pass" "$fail"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

[[ "$fail" -eq 0 ]] && exit 0 || exit 1
