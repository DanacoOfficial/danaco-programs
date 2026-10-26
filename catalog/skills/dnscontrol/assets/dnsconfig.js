// skill: dnscontrol
// danaco-id: danaco-id-0267
// program: dnscontrol
// plik: assets/dnsconfig.js
// Wzorcowa strefa: apeks A, www CNAME, poczta z MX, SPF, DMARC, CAA dla Let's Encrypt; dostawca BIND (plik).
var REG_NONE = NewRegistrar("none");
var DNS_BIND = NewDnsProvider("bind");
D("sklep-przyklad.pl", REG_NONE, DnsProvider(DNS_BIND),
  DefaultTTL(3600),
  NAMESERVER("ns1.sklep-przyklad.pl."),
  A("@", "203.0.113.10"),
  A("ns1", "203.0.113.53"),
  CNAME("www", "sklep-przyklad.pl."),
  MX("@", 10, "poczta.sklep-przyklad.pl."),
  A("poczta", "203.0.113.25"),
  SPF_BUILDER({label: "@", parts: ["v=spf1", "mx", "-all"]}),
  DMARC_BUILDER({policy: "none", rua: ["mailto:dmarc@sklep-przyklad.pl"]}),
  CAA_BUILDER({label: "@", issue: ["letsencrypt.org"], issuewild: "none"})
);
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `dnscontrol` · danaco-id-0267 · plik `assets/dnsconfig.js`
