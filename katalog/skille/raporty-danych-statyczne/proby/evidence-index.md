---
title: Sprzedaż Danaco
---

```sql sprzedaz
select * from faktury.sprzedaz
```

<BarChart data={sprzedaz} x=miesiac y=przychod title="Przychód miesięczny"/>

Łączny przychód: <Value data={sprzedaz} column=przychod agg=sum fmt=num0/> zł
