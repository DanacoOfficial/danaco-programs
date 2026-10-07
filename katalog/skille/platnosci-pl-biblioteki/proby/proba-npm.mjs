import { createRequire } from "node:module";
const require = createRequire(import.meta.url);

console.log("--- 1. import wszystkich pieciu bibliotek npm ---");
const { P24, Currency, Country, Language, Encoding } = require("@mrboombastic/node-przelewy24");
const payuIngameltd = require("@ingameltd/payu");
const payuFanth = require("@fanth/payu-sdk");
const tpaySdk = require("@fanth/tpay-sdk");
const { TpayWebhookAuth } = require("tpay-webhook-auth");
console.log("OK - piec importow bez bledu");
console.log("eksporty @ingameltd/payu:", Object.keys(payuIngameltd));
console.log("eksporty @fanth/payu-sdk:", Object.keys(payuFanth));
console.log("eksporty @fanth/tpay-sdk:", Object.keys(tpaySdk));

console.log("\n--- 2. P24.isIpValid (metoda STATYCZNA klasy, bez sieci i bez klucza) ---");
const p24 = new P24({ merchantId: 1, posId: 1, apiKey: "x", crcKey: "y", sandbox: true });
console.log("metody instancji:", Object.getOwnPropertyNames(Object.getPrototypeOf(p24)));
console.log("127.0.0.1 (na pewno spoza P24):", P24.isIpValid("127.0.0.1"));
console.log("isValidP24Options na pustym obiekcie (oczekiwane false):", p24.isValidP24Options({}));

console.log("\n--- 3. P24.verifyNotification na spreparowanym, niepoprawnym zgloszeniu ---");
try {
  const result = p24.verifyNotification({
    merchantId: 1, posId: 1, sessionId: "test", amount: 100, originAmount: 100,
    currency: "PLN", orderId: 1, methodId: 1, statement: "test", sign: "0000000000000000000000000000000000000000000000000000000000000000",
  });
  console.log("wynik (oczekiwane false):", result);
} catch (e) {
  console.log("wyjatek (dopuszczalny):", e.constructor.name, String(e).slice(0, 200));
}

console.log("\n--- 4. TpayWebhookAuth.checkSignature na blednym podpisie (realne pobranie certyfikatu root) ---");
const auth = new TpayWebhookAuth();
const start = Date.now();
try {
  const ok = await auth.checkSignature(Buffer.from("test-body"), "invalid.jws.signature");
  console.log(`wynik po ${Date.now() - start} ms (oczekiwane false):`, ok);
} catch (e) {
  console.log(`wyjatek po ${Date.now() - start} ms:`, e.constructor.name, String(e).slice(0, 300));
}

console.log("\n--- 5. PayU (@ingameltd) konstrukcja klienta sandbox, bez wywolania sieciowego ---");
const { PayU } = payuIngameltd;
const payU = new PayU("id", "secret", "300046", "klucz", { sandbox: true });
console.log("klient PayU utworzony:", typeof payU.createOrder === "function");

console.log("\n--- 6. PayU (@fanth/payu-sdk) - sprawdzenie ksztaltu API (alternatywna biblioteka) ---");
console.log("eksporty:", Object.keys(payuFanth));

console.log("\n--- 7. @fanth/tpay-sdk verifyPaymentMd5Sum (funkcja czysto lokalna, kryptograficzna) ---");
const { verifyPaymentMd5Sum } = tpaySdk;
const crypto = require("node:crypto");
const notification = { id: "123", tr_id: "TR-1", tr_amount: "100.00", tr_crc: "moj-crc" };
const securityCode = "SEKRET-TESTOWY";
const poprawnyMd5 = crypto.createHash("md5")
  .update(notification.id + notification.tr_id + notification.tr_amount + notification.tr_crc + securityCode)
  .digest("hex");
console.log("7a. poprawny md5sum - oczekiwany brak wyjatku:");
try {
  verifyPaymentMd5Sum({ ...notification, md5sum: poprawnyMd5 }, securityCode);
  console.log("OK - suma zgodna, funkcja nie rzucila wyjatku");
} catch (e) {
  console.log("NIEOCZEKIWANY wyjatek:", String(e));
}
console.log("7b. celowo zly md5sum - oczekiwany wyjatek:");
try {
  verifyPaymentMd5Sum({ ...notification, md5sum: "0".repeat(32) }, securityCode);
  console.log("NIEOCZEKIWANE: brak wyjatku dla zlej sumy");
} catch (e) {
  console.log("OK - odrzucone:", e.message);
}
