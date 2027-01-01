# Technical documentation
## Architecture
Responsive HTML/CSS/JavaScript client -> JSON HTTPS API -> SQLite. USDA queries are proxied server-side to keep the API key private. Mobile uses Capacitor to package the same client. Records are isolated by authenticated user ID. Passwords use Werkzeug hashing; opaque bearer sessions expire after 30 days. Account deletion removes records and sessions. Data export is JSON.

## API
POST /api/auth/register or login: email,password. Returns token. Send Authorization: Bearer TOKEN. GET/POST /api/records/{food,workout,weight,goal,program,recipe}; POST body {day: YYYY-MM-DD,data: object}. DELETE /api/records/{id}. GET /api/foods?q=...; POST /api/logout; DELETE /api/account.

## Food data policy
USDA FoodData Central search retrieves up to 100 results. Within these results, exact normalized descriptions, data type, brand and barcode are grouped; latest publishedDate wins. Different preparation methods and data types remain distinct. This does not guarantee globally newest records or reconcile synonymous descriptions. A full ingestion pipeline with pagination, release snapshots, curated canonical IDs and revision auditing is required for that guarantee. Nutrients are sourced per 100 g and macro values are scaled to logged grams. Missing values are not zero measurements; the dashboard totals known values only. Full source nutrient arrays are retained, but micronutrient totals are not yet displayed. Saved entries are snapshots.

## Calculations
Epley: w*(1+r/30); Brzycki: w*36/(37-r). One repetition returns actual load. Estimates are limited to 1–10 repetitions; neither is universally most accurate. Energy estimate uses mean logged intake minus 7700 times weight change in kg divided by elapsed days; requires consecutive logs. This is not a validated adaptive coaching algorithm.

## Deployment and release gates
Docker runs Waitress as a non-root user. Configure HTTPS, backups, restoration tests, monitoring, rate limiting, email verification and password recovery, session revocation policy, stronger client token storage (native keychain/keystore), strict per-record server validation, database migrations, privacy policy, dependency lockfiles and security review before public launch. SQLite is suitable for modest single-instance deployments; plan a migration for larger scale. No external analytics are included. Do not commit API keys or real user data. Review local privacy and health-related obligations. Test on real devices and with live USDA credentials. No claim of medical validation or store approval is made.
