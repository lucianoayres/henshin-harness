#!/usr/bin/env bash
# Build a disposable sample repo ("harbor-bookings") for trying /henshin:setup.
# Usage: examples/make-sandbox.sh [target-dir]   (default: ~/henshin-sandbox/harbor-bookings)
# Everything here is fictional. Tests need only python3 + pytest.
set -euo pipefail
DIR="${1:-$HOME/henshin-sandbox/harbor-bookings}"
if [ -e "$DIR" ]; then echo "Refusing: $DIR already exists. Remove it or pass another path." >&2; exit 1; fi
mkdir -p "$DIR" && cd "$DIR"
git init -q -b main

AUTHORS=("Ana Ribeiro <ana@example.com>" "Tom Okafor <tom@example.com>" "Mei Lin <mei@example.com>")
DAY0=$(( $(date +%s) - 425*86400 ))   # about 14 months ago
n=0
commit() {  # commit <message>
  local who="${AUTHORS[$((n % 3))]}" when=$(( DAY0 + n * 10 * 86400 + (n % 5) * 3600 ))
  git add -A
  GIT_AUTHOR_NAME="${who%% <*}" GIT_AUTHOR_EMAIL="$(echo "$who" | sed 's/.*<\(.*\)>/\1/')" \
  GIT_COMMITTER_NAME="${who%% <*}" GIT_COMMITTER_EMAIL="$(echo "$who" | sed 's/.*<\(.*\)>/\1/')" \
  GIT_AUTHOR_DATE="@$when" GIT_COMMITTER_DATE="@$when" git commit -q -m "$1"
  n=$((n + 1))
}

mkdir -p app/billing app/auth app/bookings tests web/src/pages .github/workflows
cat > README.md <<'EOF'
# harbor-bookings
Online berth booking for small marinas. Marina staff manage berths and arrivals;
boat owners book, pay by card (Stripe) and manage their bookings.
EOF
cat > CLAUDE.md <<'EOF'
# Team notes for agents
- Python 3.12, FastAPI. Format with ruff; type hints on public functions.
- Money is integer cents everywhere. Never use float for amounts.
- API errors return {"error": {"code", "message"}}.
- Migrations live in migrations/ (alembic); never edit an applied migration.
- Frontend: React 19 + Vite in web/. Components are function components.
- Ask Ana before changing anything in app/billing/.
EOF
cat > pyproject.toml <<'EOF'
[project]
name = "harbor-bookings"
version = "1.8.0"
requires-python = ">=3.10"
dependencies = ["fastapi==0.115.6", "sqlalchemy==2.0.36", "stripe==11.4.1", "pyjwt==2.10.1", "alembic==1.14.0"]

[tool.pytest.ini_options]
testpaths = ["tests"]
EOF
cat > fly.toml <<'EOF'
app = "harbor-bookings"
primary_region = "gru"
EOF
cat > .github/workflows/ci.yml <<'EOF'
name: ci
on: { pull_request: {}, push: { branches: [main] } }
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -e . pytest && pytest -q
      - run: cd web && npm ci && npx vitest run
  deploy:
    if: github.ref == 'refs/heads/main'
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: superfly/flyctl-actions/setup-flyctl@master
      - run: flyctl deploy --remote-only
EOF
cat > web/package.json <<'EOF'
{ "name": "harbor-web", "private": true, "type": "module",
  "scripts": { "dev": "vite", "test": "vitest" },
  "dependencies": { "react": "19.0.0", "react-dom": "19.0.0" },
  "devDependencies": { "vite": "6.0.7", "vitest": "2.1.8" } }
EOF
touch app/__init__.py app/billing/__init__.py app/auth/__init__.py app/bookings/__init__.py
cat > app/models.py <<'EOF'
from dataclasses import dataclass

@dataclass
class User:
    id: int
    email: str
    phone: str
    is_staff: bool = False

@dataclass
class Booking:
    id: int
    owner_id: int
    berth: str
    nights: int
    total_cents: int
    status: str = "confirmed"
EOF
cat > app/auth/tokens.py <<'EOF'
import os, time

SECRET = os.environ.get("JWT_SECRET", "dev-secret")

def issue(user_id: int, ttl: int = 3600) -> str:
    import jwt
    return jwt.encode({"sub": user_id, "exp": int(time.time()) + ttl}, SECRET, algorithm="HS256")

def verify(token: str) -> int:
    import jwt
    return jwt.decode(token, SECRET, algorithms=["HS256"])["sub"]
EOF
cat > app/billing/refunds.py <<'EOF'
def refund_cents(total_cents: int, hours_before_arrival: int) -> int:
    """Full refund 7+ days before arrival, 50% inside 7 days, nothing inside 48h."""
    if hours_before_arrival >= 7 * 24:
        return total_cents
    if hours_before_arrival >= 48:
        return int(total_cents * 0.5)   # truncates odd cents
    return 0
EOF
cat > app/bookings/routes.py <<'EOF'
from app.models import Booking

BOOKINGS: dict[int, Booking] = {}

def get_booking(booking_id: int, user_id: int) -> Booking:
    # TODO: check ownership
    return BOOKINGS[booking_id]
EOF
cat > tests/test_refunds.py <<'EOF'
from app.billing.refunds import refund_cents

def test_full_refund_a_week_ahead():
    assert refund_cents(10_000, 8 * 24) == 10_000

def test_partial_refund_rounding():
    # policy: round half-cents up in the customer's favour
    assert refund_cents(10_001, 72) == 5_001
EOF
cat > web/src/pages/MyBookings.tsx <<'EOF'
export function MyBookings({ bookings }: { bookings: { id: number; berth: string }[] }) {
  return <ul>{bookings.map(b => <li key={b.id}>{b.berth}</li>)}</ul>;
}
EOF
commit "Initial skeleton: models, auth, refunds"

# Churn: invoice.py and Checkout.tsx change most (hotspots), tokens.py sometimes.
for i in $(seq 1 26); do
  printf 'def line_%d(cents: int) -> int:\n    return cents + %d\n\n' "$i" "$i" >> app/billing/invoice.py
  [ $((i % 2)) -eq 0 ] && printf 'export const step%d = %d;\n' "$i" "$i" >> web/src/pages/Checkout.tsx
  [ $((i % 4)) -eq 0 ] && printf '# rotation note %d\n' "$i" >> app/auth/tokens.py
  commit "$( [ $((i % 3)) -eq 0 ] && echo "Fix invoice rounding edge case #$i" || echo "Billing: invoice line items, part $i")"
done
cat > tests/test_invoice.py <<'EOF'
from app.billing.invoice import line_1, line_2

def test_line_items_add_fees():
    assert line_1(100) == 101
    assert line_2(100) == 102
EOF
commit "Add invoice tests"
for i in $(seq 27 40); do
  printf '# berth map tweak %d\n' "$i" >> app/models.py
  commit "Berths: map and availability, part $i"
done
echo "Sandbox ready: $DIR ($(git rev-list --count HEAD) commits)"
