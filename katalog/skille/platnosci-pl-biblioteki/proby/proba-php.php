<?php
require __DIR__ . '/vendor/autoload.php';

echo "--- 1. autoload + class_exists dla trzech bibliotek PHP ---\n";
$klasy = [
    'OpenPayU_Configuration',
    'OpenPayU_Order',
    'Przelewy24\\Przelewy24',
    'Tpay\\OpenApi\\Utilities\\CacheCertificateProvider',
    'Tpay\\OpenApi\\Webhook\\JWSVerifiedPaymentNotification',
];
foreach ($klasy as $k) {
    echo ($k . ': ' . (class_exists($k) ? 'OK' : 'BRAK') . "\n");
}

echo "\n--- 2. Przelewy24::createSignature (funkcja statyczna, czysto lokalna, SHA-384) ---\n";
$sig1 = Przelewy24\Przelewy24::createSignature(['sessionId' => 'abc', 'amount' => 100]);
$sig2 = Przelewy24\Przelewy24::createSignature(['sessionId' => 'abc', 'amount' => 100]);
$sig3 = Przelewy24\Przelewy24::createSignature(['sessionId' => 'abc', 'amount' => 101]);
echo "podpis 1: $sig1 (dlugosc " . strlen($sig1) . ")\n";
echo "powtarzalnosc (1==2): " . ($sig1 === $sig2 ? 'TAK' : 'NIE') . "\n";
echo "czulosc na zmiane danych (1!=3): " . ($sig1 !== $sig3 ? 'TAK' : 'NIE') . "\n";

echo "\n--- 3. Przelewy24 - konstrukcja klienta i dostep do Config (bez sieci) ---\n";
$p24 = new Przelewy24\Przelewy24(12345, 'raportowy-klucz', 'crc-testowy', false, null);
$testy = $p24->tests();
echo "obiekt tests(): " . get_class($testy) . "\n";

echo "\n--- 4. PayU sandbox - realne polaczenie z opublikowanym w README przykladowym POS ID 300046 ---\n";
@mkdir(__DIR__ . '/cache-oauth', 0700, true);
OpenPayU_Configuration::setEnvironment('sandbox');
OpenPayU_Configuration::setMerchantPosId('300046');
OpenPayU_Configuration::setOauthClientId('300046');
OpenPayU_Configuration::setOauthClientSecret('dowolny-nieprawidlowy-sekret-do-testu');
OpenPayU_Configuration::setOauthTokenCache(new OauthCacheFile(__DIR__ . '/cache-oauth'));
try {
    $result = OpenPayU_Order::retrieve('nieistniejace-zamowienie-proba-skilla');
    echo "wynik (nieoczekiwany sukces): " . print_r($result, true) . "\n";
} catch (Throwable $e) {
    echo "wyjatek (oczekiwany - nieprawidlowe dane uwierzytelniajace): " . get_class($e) . ': ' . $e->getMessage() . "\n";
}
