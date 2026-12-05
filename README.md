# حب Jewellery: Website + Database + Admin

Mobile-first jewellery store. Python (Flask) + SQLite database. Ek hi folder, ek command se chalta hai.

## Features
- Home, Shop (search / category / sort), Product page, Cart, Checkout
- Real database (SQLite): products, stock, users, orders
- Price, sale price, stock ("Only 3 left", "Sold out"), add to cart
- Customer account: email + password signup/login, "My orders" page
- Google sign-in (button tab dikhta hai jab `GOOGLE_CLIENT_ID` set ho)
- Order place hote hi WhatsApp khulta hai aur order ki details (naam, phone, city, address, items, total) message mein aa jati hain
- Owner admin panel: dashboard, orders (status, "customer ko WhatsApp par confirm karo" button), products (add / edit / delete / image upload / stock), customers
- Animations: page-to-page curtain transition, touch ripple, sparkles, 3D tilt cards, fly-to-cart, scroll reveal

## Owner login (PEHLE PASSWORD CHANGE KAREIN: Admin > Settings)
- URL: `/admin/login`
- Username: `hubb_owner`
- Password: `Hubb@Owner2026`

Deploy karte waqt environment variables `ADMIN_USER` aur `ADMIN_PASS` se apna username/password lagayein.

## Environment variables
| Name | Kaam |
|---|---|
| `ADMIN_USER`, `ADMIN_PASS` | Owner login |
| `SECRET_KEY` | Koi bhi lambi random string |
| `DB_PATH` | Database file ki jagah (persistent disk par, e.g. `/data/hubb.db`) |
| `GOOGLE_CLIENT_ID` | Google sign-in ke liye (optional) |
| `WA_TOKEN`, `WA_PHONE_ID` | WhatsApp Cloud API se fully automatic message (optional) |

## WhatsApp kaise kaam karta hai
1. Customer order place karta hai, order database mein save hota hai.
2. Customer ke phone par WhatsApp khulta hai jis mein aapke number ke liye order ka message ready hota hai, customer Send dabata hai aur aapko message mil jata hai.
3. Admin panel > Orders > order kholen > "Ask customer to confirm on WhatsApp" dabayen, customer ko confirmation message chala jata hai.

Bina customer ke Send dabaye, server se khud message bhejna ho to WhatsApp Cloud API (Meta) chahiye. Uska `WA_TOKEN` aur `WA_PHONE_ID` set kar dein, code taiyar hai.

## Google sign-in setup
1. console.cloud.google.com > APIs & Services > Credentials > Create OAuth client ID (Web application).
2. "Authorized JavaScript origins" mein apni website ka link daalein (e.g. `https://hubb.onrender.com`).
3. Client ID ko `GOOGLE_CLIENT_ID` mein daal dein.

## Deploy (link banane ke liye): Render.com
1. Folder ko GitHub par upload karein.
2. Render > New > Blueprint (ya Web Service) > apni repo chunen. `render.yaml` sab set kar deta hai.
3. Environment variables bharein (`ADMIN_PASS`, `OWNER_WHATSAPP`, ...).
4. Deploy hone ke baad Render ek link dega (https://....onrender.com), wohi mobile par kholen.

Zaroori: database aur upload ki hui images ke liye **persistent disk** chahiye (`render.yaml` mein 1 GB disk hai, ye paid plan par milti hai). Bina disk ke free hosting par har restart par database reset ho sakta hai.

Railway, PythonAnywhere ya kisi VPS par bhi chalta hai: `pip install -r requirements.txt` aur phir `gunicorn app:app`.

## Apne computer par chalane ke liye
```
pip install -r requirements.txt
python app.py
```
Phir http://localhost:5000 kholen.

## Naya in this version
- **WhatsApp number**: orders ab `0321 3710459` par aate hain. Number code mein set hai aur Admin > Settings se kabhi bhi badal sakte hain. (Pehle Render ki purani `OWNER_WHATSAPP` setting number ko override kar rahi thi. Ab woh setting use hi nahi hoti, Render dashboard se usay delete kar dein.)
- **100 products**: 5 sections (Necklaces, Rings, Earrings, Bracelets, Sets) x 20 products, asli Unsplash photos ke saath. Purane database par bhi pehli restart par khud add ho jate hain. Aap ne jo products edit kiye woh change nahi hote.
- Home par har section ki alag rail (20 products), shop par pagination, in-stock filter, live search, saved items (heart), product page par zoom / share / "Order on WhatsApp" / "Buy now".
- Touch dynamics: card touch par 3D tilt + glare + press-in, haptic buzz (Android), heart pop, add-to-cart tick, tez page transition.
- Security: secret key database mein khud ban jati hai, admin login par brute-force limit, admin password Settings se change.
- Products ki photos `catalog.py` mein hain. Kisi product ki photo badalni ho to Admin > Products > Edit mein link ya upload daalein.
