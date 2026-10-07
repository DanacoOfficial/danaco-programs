var REG_NONE = NewRegistrar("none");
var DNS_BIND = NewDnsProvider("bind", "BIND");

D("nexus-test.przyklad.pl", REG_NONE,
  DnsProvider(DNS_BIND),
  A("@", "203.0.113.10"),
  A("www", "203.0.113.10"),
  CNAME("mail", "nexus-test.przyklad.pl.")
);
