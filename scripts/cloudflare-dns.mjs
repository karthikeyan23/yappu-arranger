#!/usr/bin/env node
// Point asaialavi.org at GitHub Pages through the Cloudflare DNS API.
//
//   read -rs CF_API_TOKEN && export CF_API_TOKEN
//   node scripts/cloudflare-dns.mjs            # show what would change
//   node scripts/cloudflare-dns.mjs --apply    # make the changes
//   add --domain=example.org to use another zone
//
// The token needs only "Zone → DNS → Edit" for this one zone. It is read from the
// environment and never printed. Records are DNS-only (grey cloud): GitHub must see
// its own IPs to issue the HTTPS certificate.
//
// Other A / AAAA / CNAME records on the apex or www (such as parking records) would
// clash with GitHub's. They are listed, and removed only with --remove-others.

const DOMAIN = (process.argv.find(a => a.startsWith("--domain=")) || "--domain=asaialavi.org").slice(9);
const PAGES_HOST = "karthikeyan23.github.io";
const WANT = [
  ...["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"].map(ip => ({ type: "A", name: DOMAIN, content: ip })),
  ...["2606:50c0:8000::153", "2606:50c0:8001::153", "2606:50c0:8002::153", "2606:50c0:8003::153"].map(ip => ({ type: "AAAA", name: DOMAIN, content: ip })),
  { type: "CNAME", name: `www.${DOMAIN}`, content: PAGES_HOST },
];

const apply = process.argv.includes("--apply");
const removeOthers = process.argv.includes("--remove-others");
// Forgive stray whitespace, quotes or a pasted "Bearer " prefix; never print the token itself.
const token = (process.env.CF_API_TOKEN || "").trim().replace(/^["']|["']$/g, "").replace(/^Bearer\s+/i, "");
if (!token) {
  console.error("Set CF_API_TOKEN first:  read -rs CF_API_TOKEN && export CF_API_TOKEN");
  process.exit(1);
}
if (/^[0-9a-f]{37}$/i.test(token)) {
  console.error("This looks like the Global API Key, not an API token. Create a token instead:\n" +
    `My Profile → API Tokens → Create Token → "Edit zone DNS" template → zone ${DOMAIN}.`);
  process.exit(1);
}
if (/\s/.test(token) || !/^[\x21-\x7e]+$/.test(token)) {
  console.error(`The token contains spaces or unusual characters (${token.length} characters long). Copy it again and re-enter it.`);
  process.exit(1);
}

async function cf(path, init = {}) {
  const res = await fetch(`https://api.cloudflare.com/client/v4${path}`, {
    ...init,
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
  });
  const body = await res.json();
  if (!body.success) {
    const detail = body.errors.flatMap(e => [`${e.code} ${e.message}`, ...(e.error_chain || []).map(c => `  ${c.code} ${c.message}`)]);
    throw new Error(`${init.method || "GET"} ${path}:\n${detail.join("\n")}`);
  }
  return body.result;
}

// Check the token before anything else, so a bad paste gives a clear message.
try {
  const check = await cf("/user/tokens/verify");
  if (check.status !== "active") throw new Error(`token status is ${check.status}`);
} catch (e) {
  console.error(`Cloudflare did not accept the token.\n${e.message}\n\n` +
    "Make sure you copied the API token shown once after \"Create Token\" (about 40 characters), " +
    "not the Global API Key or the token's ID.");
  process.exit(1);
}

const sameIp = (a, b) => a.toLowerCase().replace(/(^|:)0+(?=\w)/g, "$1") === b.toLowerCase().replace(/(^|:)0+(?=\w)/g, "$1");
const matches = (r, w) => r.type === w.type && r.name === w.name && (r.type === "CNAME" ? r.content.toLowerCase() === w.content : sameIp(r.content, w.content));

const [zone] = await cf(`/zones?name=${DOMAIN}`);
if (!zone) {
  const visible = (await cf("/zones?per_page=50")).map(z => `${z.name} (${z.status})`);
  console.error(`${DOMAIN} is not a zone this token can see.\n` +
    (visible.length ? `Zones it can see: ${visible.join(", ")}` : "It can see no zones at all.") + "\n\n" +
    "Either the token was limited to another zone (edit its Zone Resources), or the domain is not yet a zone\n" +
    "in this Cloudflare account (check Domain Registration → Manage Domains, and Websites).");
  process.exit(1);
}
console.log(`Zone ${DOMAIN} (${zone.status}), nameservers: ${zone.name_servers.join(", ")}`);
const records = await cf(`/zones/${zone.id}/dns_records?per_page=500`);

const plan = [];
for (const w of WANT) {
  const found = records.find(r => matches(r, w));
  if (!found) plan.push({ action: "create", rec: w });
  else if (found.proxied) plan.push({ action: "unproxy", rec: found });
}
const others = records.filter(r => ["A", "AAAA", "CNAME"].includes(r.type) && [DOMAIN, `www.${DOMAIN}`].includes(r.name) && !WANT.some(w => matches(r, w)));
for (const r of others) plan.push({ action: removeOthers ? "delete" : "clash", rec: r });

if (!plan.length) { console.log("All GitHub Pages records are already in place."); process.exit(0); }
for (const { action, rec } of plan) console.log(`${action.padEnd(8)} ${rec.type.padEnd(5)} ${rec.name.padEnd(20)} ${rec.content}`);
if (others.length && !removeOthers) console.log("\n'clash' records would stop GitHub Pages working. Rerun with --remove-others to delete them.");
if (!apply) { console.log("\nNothing changed. Rerun with --apply to make these changes."); process.exit(0); }

for (const { action, rec } of plan) {
  if (action === "create") await cf(`/zones/${zone.id}/dns_records`, { method: "POST", body: JSON.stringify({ ...rec, ttl: 1, proxied: false }) });
  if (action === "unproxy") await cf(`/zones/${zone.id}/dns_records/${rec.id}`, { method: "PATCH", body: JSON.stringify({ proxied: false }) });
  if (action === "delete") await cf(`/zones/${zone.id}/dns_records/${rec.id}`, { method: "DELETE" });
}
console.log("\nDone.");
