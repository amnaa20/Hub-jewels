import os, re, json, time, sqlite3, secrets, urllib.parse, urllib.request
from datetime import datetime
from functools import wraps
from flask import (Flask, g, render_template, request, redirect, url_for,
                   session, jsonify, flash, abort)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from catalog import CATALOG

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE, "hubb.db"))
UPLOAD_DIR = os.path.join(BASE, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["PERMANENT_SESSION_LIFETIME"] = 60 * 60 * 24 * 60

# ---- Owner settings ----
DEFAULT_OWNER_WA = "923213710459"     # 0321 3710459: orders are confirmed on this WhatsApp number
DEFAULT_ADMIN_PASS = "Hubb@Owner2026"
ADMIN_USER = os.environ.get("ADMIN_USER", "hubb_owner")
ADMIN_PASS = os.environ.get("ADMIN_PASS", DEFAULT_ADMIN_PASS)
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
WA_TOKEN = os.environ.get("WA_TOKEN", "")        # optional: WhatsApp Cloud API
WA_PHONE_ID = os.environ.get("WA_PHONE_ID", "")  # optional: WhatsApp Cloud API
CURRENCY = os.environ.get("CURRENCY", "Rs.")
STATUSES = ["Pending", "Confirmed", "Shipped", "Delivered", "Cancelled"]
PAGE_SIZE = 24
CAT_ORDER = ["Necklaces", "Rings", "Earrings", "Bracelets", "Sets"]
FALLBACK_IMG = {"Necklaces": "img/necklace-pearl.svg", "Rings": "img/ring-rose.svg",
                "Earrings": "img/earrings-drop.svg", "Bracelets": "img/bracelet-charm.svg",
                "Sets": "img/set-bridal.svg"}


def normalize_phone(num):
    """Turn 0321-3710459 / +92 321 3710459 / 3213710459 into 923213710459 (WhatsApp format)."""
    d = re.sub(r"\D", "", num or "")
    if d.startswith("00"): d = d[2:]
    if d.startswith("0"): d = "92" + d[1:]
    elif len(d) == 10 and d.startswith("3"): d = "92" + d
    return d


# The secret key is stored in the database if SECRET_KEY is not set, so sessions are always signed with a private key.
_boot = sqlite3.connect(DB_PATH)
_boot.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
_sk = os.environ.get("SECRET_KEY")
if not _sk:
    r = _boot.execute("SELECT value FROM settings WHERE key='secret_key'").fetchone()
    if r: _sk = r[0]
    else:
        _sk = secrets.token_hex(32)
        _boot.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('secret_key',?)", (_sk,))
_boot.commit(); _boot.close()
app.secret_key = _sk

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL, password_hash TEXT, google_id TEXT,
  phone TEXT, city TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS products(
  id INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL, category TEXT NOT NULL, description TEXT,
  price INTEGER NOT NULL, old_price INTEGER, stock INTEGER NOT NULL DEFAULT 0,
  image TEXT, featured INTEGER DEFAULT 0, created TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS orders(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, name TEXT, phone TEXT,
  email TEXT, city TEXT, address TEXT, note TEXT, total INTEGER,
  status TEXT DEFAULT 'Pending', created TEXT);
CREATE TABLE IF NOT EXISTS order_items(
  id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, product_id INTEGER,
  name TEXT, price INTEGER, qty INTEGER);
"""

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d: d.close()

def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or secrets.token_hex(3)

def init_db():
    c = sqlite3.connect(DB_PATH)
    c.executescript(SCHEMA)
    c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('owner_whatsapp',?)", (DEFAULT_OWNER_WA,))
    # one-time catalog sync: adds the 100-product catalog to new AND existing databases
    # (never overwrites products you edited; never brings back ones you deleted later)
    if not c.execute("SELECT 1 FROM settings WHERE key='catalog_v4'").fetchone():
        now = datetime.utcnow().isoformat()
        for n, cat, d, p, op, st, img, f in CATALOG:
            slug = slugify(n)
            row = c.execute("SELECT id, image FROM products WHERE slug=?", (slug,)).fetchone()
            if not row:
                c.execute("INSERT INTO products(slug,name,category,description,price,old_price,stock,image,featured,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (slug, n, cat, d, p, op, st, img, f, now))
            elif (row[1] or "").startswith("img/"):
                c.execute("UPDATE products SET image=? WHERE id=?", (img, row[0]))
        c.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('catalog_v4','1')")
    c.commit(); c.close()

init_db()

# ---------------- helpers ----------------
def get_setting(k, default=None):
    r = db().execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone()
    return r["value"] if r else default

def set_setting(k, v):
    db().execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)", (k, v)); db().commit()

def owner_wa():
    return normalize_phone(get_setting("owner_whatsapp", DEFAULT_OWNER_WA)) or DEFAULT_OWNER_WA

def using_default_pass():
    return not get_setting("admin_pass_hash") and ADMIN_PASS == DEFAULT_ADMIN_PASS

def check_admin_pass(p):
    h = get_setting("admin_pass_hash")
    if h: return check_password_hash(h, p)
    return secrets.compare_digest(p, ADMIN_PASS)

_attempts = {}
def too_many_attempts(key, limit=8, window=600):
    now = time.time()
    lst = [t for t in _attempts.get(key, []) if now - t < window]
    _attempts[key] = lst
    return len(lst) >= limit

def hit_attempt(key):
    _attempts.setdefault(key, []).append(time.time())

@app.after_request
def secure_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return resp

@app.template_global()
def pimg(p):
    return p["image"] if (p["image"] or "").startswith("http") else url_for("static", filename=p["image"] or "img/placeholder.svg")

@app.template_global()
def pfallback(p):
    return url_for("static", filename=FALLBACK_IMG.get(p["category"], "img/placeholder.svg"))

@app.template_global()
def asset(path):
    try: v = int(os.path.getmtime(os.path.join(BASE, "static", path)))
    except OSError: v = 0
    return url_for("static", filename=path, v=v)

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]

@app.before_request
def csrf_protect():
    if request.method == "POST":
        sent = request.form.get("csrf") or request.headers.get("X-CSRF") or ""
        if not sent or sent != session.get("csrf"):
            abort(400, "Session expired. Please refresh the page and try again.")

def current_user():
    uid = session.get("uid")
    if not uid: return None
    return db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()

def login_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("uid"):
            return redirect(url_for("login", next=request.path))
        return f(*a, **k)
    return w

def admin_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*a, **k)
    return w

def cart_items():
    cart = session.get("cart", {})
    items, total = [], 0
    for pid, qty in cart.items():
        p = db().execute("SELECT * FROM products WHERE id=?", (int(pid),)).fetchone()
        if not p: continue
        q = max(1, min(int(qty), p["stock"])) if p["stock"] > 0 else 0
        if q == 0: continue
        items.append({"p": p, "qty": q, "line": q * p["price"]})
        total += q * p["price"]
    return items, total

def cart_count():
    return sum(int(v) for v in session.get("cart", {}).values())

@app.context_processor
def inject():
    ow = owner_wa()
    return dict(me=current_user(), cart_count=cart_count(), csrf=csrf_token(),
                CUR=CURRENCY, google_id=GOOGLE_CLIENT_ID, is_admin=bool(session.get("admin")),
                fab_wa=wa_link(ow, "Assalam o Alaikum! I have a question about حب jewellery."))

@app.template_filter("money")
def money(v):
    return f"{CURRENCY} {int(v):,}"

@app.template_filter("pretty")
def pretty(s):
    try: return datetime.fromisoformat(s).strftime("%d %b %Y, %H:%M")
    except Exception: return s

def wa_link(number, text):
    return f"https://wa.me/{number}?text=" + urllib.parse.quote(text)

def send_whatsapp_cloud(text):
    """Optional: fully automatic message to the owner via WhatsApp Cloud API."""
    if not (WA_TOKEN and WA_PHONE_ID): return False
    try:
        body = json.dumps({"messaging_product": "whatsapp", "to": owner_wa(),
                           "type": "text", "text": {"body": text}}).encode()
        req = urllib.request.Request(f"https://graph.facebook.com/v20.0/{WA_PHONE_ID}/messages",
              data=body, headers={"Authorization": f"Bearer {WA_TOKEN}", "Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=8)
        return True
    except Exception:
        return False

def order_text(order, items):
    lines = [f"🛍 *New Order #{order['id']}* - حب",
             f"Name: {order['name']}", f"Phone: {order['phone']}", f"City: {order['city']}",
             f"Address: {order['address']}"]
    if order["email"]: lines.append(f"Email: {order['email']}")
    lines.append("")
    for i in items: lines.append(f"• {i['name']} x{i['qty']} = {money(i['price']*i['qty'])}")
    lines += ["", f"*Total: {money(order['total'])}*", "Please confirm this order."]
    return "\n".join(lines)

# ---------------- storefront ----------------
def img_row(r):
    return {"id": r["id"], "name": r["name"], "price": r["price"], "category": r["category"],
            "stock": r["stock"], "old_price": r["old_price"], "image": pimg(r), "fallback": pfallback(r),
            "url": url_for("product", slug=r["slug"])}

@app.route("/")
def home():
    d = db()
    cat_rows = {r["category"]: r["n"] for r in d.execute("SELECT category, COUNT(*) n FROM products GROUP BY category")}
    order = [c for c in CAT_ORDER if c in cat_rows] + sorted(c for c in cat_rows if c not in CAT_ORDER)
    rails = []
    for c in order:
        items = d.execute("SELECT * FROM products WHERE category=? ORDER BY featured DESC, id ASC LIMIT 20", (c,)).fetchall()
        rails.append({"name": c, "n": cat_rows[c], "prods": items, "cover": items[0] if items else None})
    featured = d.execute("SELECT * FROM products WHERE featured=1 AND stock>0 ORDER BY id DESC LIMIT 8").fetchall()
    return render_template("home.html", rails=rails, featured=featured,
                           total=sum(cat_rows.values()), hero=featured[:3])

@app.route("/shop")
def shop():
    cat = request.args.get("cat", "")
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "new")
    instock = request.args.get("stock") == "1"
    try: page = max(1, int(request.args.get("page", 1)))
    except ValueError: page = 1
    where, args = " WHERE 1=1", []
    if cat: where += " AND category=?"; args.append(cat)
    if q: where += " AND (name LIKE ? OR description LIKE ? OR category LIKE ?)"; args += [f"%{q}%"] * 3
    if instock: where += " AND stock>0"
    order = {"low": " ORDER BY price ASC", "high": " ORDER BY price DESC", "az": " ORDER BY name ASC",
             "pop": " ORDER BY featured DESC, id ASC"}.get(sort, " ORDER BY id DESC")
    d = db()
    total = d.execute("SELECT COUNT(*) FROM products" + where, args).fetchone()[0]
    pages = max(1, -(-total // PAGE_SIZE)); page = min(page, pages)
    prods = d.execute("SELECT * FROM products" + where + order + " LIMIT ? OFFSET ?", args + [PAGE_SIZE, (page - 1) * PAGE_SIZE]).fetchall()
    counts = {r["category"]: r["n"] for r in d.execute("SELECT category, COUNT(*) n FROM products GROUP BY category")}
    cats = [c for c in CAT_ORDER if c in counts] + sorted(c for c in counts if c not in CAT_ORDER)
    return render_template("shop.html", prods=prods, cats=cats, counts=counts, all_count=sum(counts.values()),
                           cat=cat, q=q, sort=sort, instock=instock, page=page, pages=pages, total=total)

@app.route("/product/<slug>")
def product(slug):
    p = db().execute("SELECT * FROM products WHERE slug=?", (slug,)).fetchone()
    if not p: abort(404)
    more = db().execute("SELECT * FROM products WHERE category=? AND id!=? ORDER BY featured DESC, id ASC LIMIT 8", (p["category"], p["id"])).fetchall()
    link = request.url_root.rstrip("/") + url_for("product", slug=p["slug"])
    ask = wa_link(owner_wa(), f"Assalam o Alaikum! I want to order: {p['name']} ({money(p['price'])}).\n{link}")
    return render_template("product.html", p=p, more=more, ask=ask)

@app.route("/search.json")
def search_json():
    q = request.args.get("q", "").strip()
    if len(q) < 2: return jsonify([])
    rows = db().execute("SELECT * FROM products WHERE name LIKE ? OR category LIKE ? OR description LIKE ? ORDER BY stock>0 DESC, featured DESC LIMIT 7",
                        (f"%{q}%",) * 3).fetchall()
    return jsonify([img_row(r) for r in rows])

@app.route("/api/products")
def api_products():
    ids = [int(x) for x in re.findall(r"\d+", request.args.get("ids", ""))][:60]
    if not ids: return jsonify([])
    rows = db().execute(f"SELECT * FROM products WHERE id IN ({','.join('?' * len(ids))})", ids).fetchall()
    return jsonify([img_row(r) for r in rows])

@app.route("/wishlist")
def wishlist():
    return render_template("wishlist.html")

@app.route("/cart")
def cart():
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/add", methods=["POST"])
def cart_add():
    data = request.get_json(silent=True) or request.form
    try: pid = str(int(data.get("id", 0))); qty = max(1, int(data.get("qty", 1)))
    except (TypeError, ValueError): return jsonify(ok=False, msg="Bad request"), 400
    p = db().execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    if not p: return jsonify(ok=False, msg="Product not found"), 404
    if p["stock"] <= 0: return jsonify(ok=False, msg="Sorry, this item is out of stock"), 400
    cart = session.get("cart", {})
    new = min(int(cart.get(pid, 0)) + qty, p["stock"])
    cart[pid] = new; session["cart"] = cart
    return jsonify(ok=True, count=cart_count(), msg=f"{p['name']} added to cart" + (" (max stock reached)" if new >= p["stock"] else ""))

@app.route("/cart/update", methods=["POST"])
def cart_update():
    pid = str(int(request.form.get("id", 0))); qty = int(request.form.get("qty", 0))
    if request.form.get("remove"): qty = 0
    cart = session.get("cart", {})
    if qty <= 0: cart.pop(pid, None)
    else: cart[pid] = qty
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = cart_items()
    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("shop"))
    me = current_user()
    if request.method == "POST":
        f = request.form
        name, phone, city, address = [f.get(k, "").strip() for k in ("name", "phone", "city", "address")]
        email = f.get("email", "").strip() or (me["email"] if me else "")
        if not (name and phone and city and address):
            flash("Please fill name, phone, city and address."); return render_template("checkout.html", items=items, total=total, me=me)
        if not (10 <= len(normalize_phone(phone)) <= 14):
            flash("Please enter a valid phone / WhatsApp number, e.g. 0321 3710459."); return render_template("checkout.html", items=items, total=total, me=me)
        d = db()
        # re-check stock inside a transaction
        for i in items:
            row = d.execute("SELECT stock FROM products WHERE id=?", (i["p"]["id"],)).fetchone()
            if row["stock"] < i["qty"]:
                flash(f"Only {row['stock']} left of {i['p']['name']}."); return redirect(url_for("cart"))
        cur = d.execute("INSERT INTO orders(user_id,name,phone,email,city,address,note,total,status,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (me["id"] if me else None, name, phone, email, city, address, f.get("note", ""), total, "Pending", datetime.utcnow().isoformat()))
        oid = cur.lastrowid
        for i in items:
            d.execute("INSERT INTO order_items(order_id,product_id,name,price,qty) VALUES(?,?,?,?,?)", (oid, i["p"]["id"], i["p"]["name"], i["p"]["price"], i["qty"]))
            d.execute("UPDATE products SET stock=stock-? WHERE id=?", (i["qty"], i["p"]["id"]))
        d.commit()
        session["cart"] = {}
        order = d.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        its = d.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)).fetchall()
        send_whatsapp_cloud(order_text(order, its))
        session.setdefault("my_orders", []); session["my_orders"] = session["my_orders"] + [oid]
        return redirect(url_for("order_done", oid=oid))
    return render_template("checkout.html", items=items, total=total, me=me)

@app.route("/order/<int:oid>")
def order_done(oid):
    d = db()
    order = d.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not order: abort(404)
    me = current_user()
    allowed = oid in session.get("my_orders", []) or (me and order["user_id"] == me["id"])
    if not allowed and not session.get("admin"): abort(403)
    its = d.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)).fetchall()
    return render_template("order_done.html", order=order, items=its,
                           wa=wa_link(owner_wa(), order_text(order, its)))

# ---------------- accounts ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        f = request.form
        name, email, pw = f.get("name", "").strip(), f.get("email", "").strip().lower(), f.get("password", "")
        if not (name and re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) and len(pw) >= 6):
            flash("Enter a name, a valid email and a password of 6+ characters.")
            return render_template("signup.html")
        d = db()
        if d.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            flash("An account with this email already exists. Please log in.")
            return redirect(url_for("login"))
        cur = d.execute("INSERT INTO users(name,email,password_hash,phone,city,created) VALUES(?,?,?,?,?,?)",
                        (name, email, generate_password_hash(pw), f.get("phone", ""), f.get("city", ""), datetime.utcnow().isoformat()))
        d.commit(); session["uid"] = cur.lastrowid
        flash(f"Welcome to حب, {name}!")
        return redirect(request.args.get("next") or url_for("account"))
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email, pw = request.form.get("email", "").strip().lower(), request.form.get("password", "")
        u = db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if u and u["password_hash"] and check_password_hash(u["password_hash"], pw):
            session["uid"] = u["id"]
            return redirect(request.args.get("next") or url_for("account"))
        flash("Wrong email or password.")
    return render_template("login.html")

@app.route("/auth/google", methods=["POST"])
def auth_google():
    if not GOOGLE_CLIENT_ID: return jsonify(ok=False, msg="Google sign-in is not configured"), 400
    cred = (request.get_json(silent=True) or {}).get("credential", "")
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/tokeninfo?id_token=" + urllib.parse.quote(cred), timeout=8) as r:
            info = json.loads(r.read())
    except Exception:
        return jsonify(ok=False, msg="Could not verify Google sign-in"), 400
    if info.get("aud") != GOOGLE_CLIENT_ID or info.get("email_verified") not in ("true", True):
        return jsonify(ok=False, msg="Google sign-in rejected"), 400
    email = info["email"].lower(); d = db()
    u = d.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not u:
        cur = d.execute("INSERT INTO users(name,email,google_id,created) VALUES(?,?,?,?)",
                        (info.get("name", email.split("@")[0]), email, info.get("sub"), datetime.utcnow().isoformat()))
        d.commit(); uid = cur.lastrowid
    else:
        uid = u["id"]
        if not u["google_id"]:
            d.execute("UPDATE users SET google_id=? WHERE id=?", (info.get("sub"), uid)); d.commit()
    session["uid"] = uid
    return jsonify(ok=True, next=request.args.get("next") or url_for("account"))

@app.route("/logout", methods=["POST"])
def logout():
    session.pop("uid", None)
    return redirect(url_for("home"))

@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    d = db(); me = current_user()
    if request.method == "POST":
        d.execute("UPDATE users SET name=?, phone=?, city=? WHERE id=?",
                  (request.form.get("name", me["name"]).strip(), request.form.get("phone", ""), request.form.get("city", ""), me["id"]))
        d.commit(); flash("Profile saved."); return redirect(url_for("account"))
    orders = d.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (me["id"],)).fetchall()
    return render_template("account.html", orders=orders)

# ---------------- admin ----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        key = "admin:" + (request.headers.get("X-Forwarded-For", request.remote_addr) or "").split(",")[0].strip()
        if too_many_attempts(key):
            flash("Too many attempts. Please wait 10 minutes and try again."); return render_template("admin_login.html")
        ok_u = secrets.compare_digest(request.form.get("username", ""), ADMIN_USER)
        ok_p = check_admin_pass(request.form.get("password", ""))
        if ok_u and ok_p:
            session["admin"] = True; session.permanent = True
            return redirect(url_for("admin"))
        hit_attempt(key)
        flash("Wrong admin username or password.")
    return render_template("admin_login.html")

@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("admin", None); return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def admin():
    d = db()
    stats = dict(
        orders=d.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        pending=d.execute("SELECT COUNT(*) FROM orders WHERE status='Pending'").fetchone()[0],
        revenue=d.execute("SELECT COALESCE(SUM(total),0) FROM orders WHERE status!='Cancelled'").fetchone()[0],
        products=d.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        users=d.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        low=d.execute("SELECT COUNT(*) FROM products WHERE stock<=3").fetchone()[0])
    recent = d.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 8").fetchall()
    lowlist = d.execute("SELECT * FROM products WHERE stock<=3 ORDER BY stock ASC, id DESC LIMIT 8").fetchall()
    return render_template("admin.html", stats=stats, recent=recent, lowlist=lowlist,
                           default_pass=using_default_pass(), owner=owner_wa())

@app.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def admin_settings():
    if request.method == "POST":
        f = request.form
        if f.get("action") == "wa":
            num = normalize_phone(f.get("whatsapp", ""))
            if not (10 <= len(num) <= 14):
                flash("Enter a valid WhatsApp number, e.g. 0321 3710459.")
            else:
                set_setting("owner_whatsapp", num); flash(f"Order WhatsApp number saved: +{num}")
        elif f.get("action") == "pass":
            if not check_admin_pass(f.get("current", "")): flash("Current password is wrong.")
            elif len(f.get("new", "")) < 8: flash("New password must be at least 8 characters.")
            elif f.get("new") != f.get("again"): flash("The two new passwords do not match.")
            else:
                set_setting("admin_pass_hash", generate_password_hash(f["new"])); flash("Password changed.")
        return redirect(url_for("admin_settings"))
    return render_template("admin_settings.html", owner=owner_wa(), default_pass=using_default_pass())

@app.route("/admin/products")
@admin_required
def admin_products():
    return render_template("admin_products.html", prods=db().execute("SELECT * FROM products ORDER BY id DESC").fetchall())

def save_image(file):
    if not file or not file.filename: return None
    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ("jpg", "jpeg", "png", "webp", "gif"): return None
    name = secrets.token_hex(6) + "-" + secure_filename(file.filename)
    file.save(os.path.join(UPLOAD_DIR, name))
    return "uploads/" + name

@app.route("/admin/product/new", methods=["GET", "POST"])
@app.route("/admin/product/<int:pid>", methods=["GET", "POST"])
@admin_required
def admin_product(pid=None):
    d = db()
    p = d.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone() if pid else None
    if pid and not p: abort(404)
    if request.method == "POST":
        f = request.form
        name = f.get("name", "").strip()
        if not name:
            flash("Product name is required."); return render_template("admin_product.html", p=p)
        img = save_image(request.files.get("image_file")) or f.get("image_url", "").strip() or (p["image"] if p else "img/placeholder.svg")
        vals = (name, f.get("category", "Rings").strip(), f.get("description", ""), int(f.get("price") or 0),
                int(f.get("old_price") or 0) or None, int(f.get("stock") or 0), img, 1 if f.get("featured") else 0)
        if p:
            d.execute("UPDATE products SET name=?,category=?,description=?,price=?,old_price=?,stock=?,image=?,featured=? WHERE id=?", vals + (p["id"],))
        else:
            slug, n = slugify(name), 1
            while d.execute("SELECT 1 FROM products WHERE slug=?", (slug,)).fetchone():
                n += 1; slug = f"{slugify(name)}-{n}"
            d.execute("INSERT INTO products(name,category,description,price,old_price,stock,image,featured,slug,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      vals + (slug, datetime.utcnow().isoformat()))
        d.commit(); flash("Product saved."); return redirect(url_for("admin_products"))
    return render_template("admin_product.html", p=p)

@app.route("/admin/product/<int:pid>/delete", methods=["POST"])
@admin_required
def admin_product_delete(pid):
    db().execute("DELETE FROM products WHERE id=?", (pid,)); db().commit()
    flash("Product deleted."); return redirect(url_for("admin_products"))

@app.route("/admin/orders")
@admin_required
def admin_orders():
    st = request.args.get("status", "")
    rows = db().execute("SELECT * FROM orders" + (" WHERE status=?" if st else "") + " ORDER BY id DESC", (st,) if st else ()).fetchall()
    return render_template("admin_orders.html", orders=rows, st=st, statuses=STATUSES)

@app.route("/admin/order/<int:oid>", methods=["GET", "POST"])
@admin_required
def admin_order(oid):
    d = db()
    o = d.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not o: abort(404)
    if request.method == "POST":
        new = request.form.get("status")
        if new in STATUSES:
            if new == "Cancelled" and o["status"] != "Cancelled":  # return stock
                for i in d.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)):
                    d.execute("UPDATE products SET stock=stock+? WHERE id=?", (i["qty"], i["product_id"]))
            d.execute("UPDATE orders SET status=? WHERE id=?", (new, oid)); d.commit()
            flash(f"Order #{oid} marked {new}.")
        return redirect(url_for("admin_order", oid=oid))
    its = d.execute("SELECT * FROM order_items WHERE order_id=?", (oid,)).fetchall()
    cust = normalize_phone(o["phone"])
    msg = (f"Assalam o Alaikum {o['name']}! Aap ne حب se order #{oid} place kiya hai "
           f"(total {money(o['total'])}). Kya aap confirm karte hain? Delivery address: {o['address']}, {o['city']}.")
    return render_template("admin_order.html", o=o, items=its, statuses=STATUSES, wa_customer=wa_link(cust, msg))

@app.route("/admin/users")
@admin_required
def admin_users():
    return render_template("admin_users.html", users=db().execute("SELECT * FROM users ORDER BY id DESC").fetchall())

@app.errorhandler(404)
def nf(_): return render_template("error.html", code=404, msg="This page wandered off."), 404
@app.errorhandler(403)
def fb(_): return render_template("error.html", code=403, msg="You can't view this page."), 403
@app.errorhandler(500)
def se(_): return render_template("error.html", code=500, msg="Something went wrong on our side. Please try again."), 500
@app.errorhandler(400)
def br(e): return render_template("error.html", code=400, msg=getattr(e, "description", "Bad request")), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
