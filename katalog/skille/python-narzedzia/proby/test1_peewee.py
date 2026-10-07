import peewee as pw
db = pw.SqliteDatabase("test.db")
class Zadanie(pw.Model):
    nazwa = pw.CharField()
    zrobione = pw.BooleanField(default=False)
    class Meta:
        database = db
db.connect()
db.create_tables([Zadanie])
Zadanie.create(nazwa="Sprawdzić skille", zrobione=False)
Zadanie.create(nazwa="Napisać SKILL.md", zrobione=True)
for z in Zadanie.select().where(Zadanie.zrobione == True):
    print(z.id, z.nazwa, z.zrobione)
db.close()
