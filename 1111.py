import psycopg2

conn = psycopg2.connect(
    dbname="imtihon_20.10.2025",
    user="postgres",
    password="123",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

class Odam:
    def __init__(self, name, login, parol, tel):
        self.name = name
        self.login = login
        self.parol = parol
        self.tel = tel
        self.savatcha = []
        self.karta = []
        self.oldim = []

    def savatcha_k(self):
        print("\n===== Tanlab olingan mahsulotlar =====")
        if self.savatcha:
            for j in self.savatcha:
                print(f"{j.nomi} | {j.kg} kg | {j.narxi} so'm")
        else:
            print("Savatchangiz bo'sh!")

    def xarid_tarixi(self):
        if self.oldim:
            print(f"\n--- {self.name}ning xaridlari ---")
            jami = 0
            for i in self.oldim:
                print(f"{i.nomi} - {i.kg} kg - {i.narxi} so'm")
                jami += i.narxi
            print(f"Jami summa: {jami} so'm")
        else:
            print(f"{self.name} hali xarid qilmagan.")


class Mahsulotlar:
    def __init__(self, nomi, kg, narxi):
        self.nomi = nomi
        self.kg = int(kg)
        self.narxi = int(narxi)


class Karta:
    def __init__(self, nomida, tel, pin, balans, holati, raqam):
        self.nomida = nomida
        self.tel = tel
        self.pin = pin
        self.balans = int(balans)
        self.holati = holati
        self.raqam = raqam


class Market:
    def __init__(self, nomi, manzil):
        self.nomi = nomi
        self.manzil = manzil
        self.baza = []
        self.xodimlar = []
        self.kartalar=[]
        self.foydalanuvchilar = []
        self.market_balans = 0

    def mahsulot_qoshish(self):
        nomi = input("Mahsulot nomi: ")
        kg = int(input("Necha kg: "))
        narxi = int(input("Narxi (so'm/kg): "))
        self.baza.append(Mahsulotlar(nomi, kg, narxi))
        cursor.execute("INSERT INTO mahsulotlar (nomi, kg, narxi) VALUES (%s, %s, %s)", (nomi, kg, narxi))
        conn.commit()
        print(f"{nomi} qo'shildi!")

    def mahsulot_korish(self):
        print("\n===== Mahsulotlar =====")
        cursor.execute("SELECT * FROM mahsulotlar")
        rows = cursor.fetchall()
        if not rows:
            print("Mahsulotlar mavjud emas.")
        for i, m in enumerate(rows, start=1):
            print(f"{i}. {m[1]} - {m[2]} kg - {m[3]} so'm/kg")

    def mahsulot_tahrirlash(self):
        self.mahsulot_korish()
        cursor.execute("SELECT * FROM mahsulotlar")
        rows = cursor.fetchall()
        if not rows:
            return
        try:
            tanlov = int(input("Qaysi mahsulotni tahrirlamoqchisiz (raqam): "))
            if 1 <= tanlov <= len(rows):
                m = rows[tanlov - 1]
                yangi_nomi = input(f"Yangi nomi ({m[1]}): ") or m[1]
                yangi_kg = input(f"Yangi kg ({m[2]}): ") or m[2]
                yangi_narxi = input(f"Yangi narxi ({m[3]}): ") or m[3]
                cursor.execute("UPDATE mahsulotlar SET nomi=%s, kg=%s, narxi=%s WHERE id=%s", (yangi_nomi, yangi_kg, yangi_narxi, m[0]))
                conn.commit()
                print("Mahsulot tahrirlandi!")
            else:
                print("Noto'g'ri raqam!")
        except ValueError:
            print("Faqat raqam kiriting!")

    def sotuv_qoshish(self):
        print("\n=== Yangi sotuvchi qo'shish ===")
        ism = input("Ism: ")
        login = input("Login: ")
        parol = input("Parol: ")
        tel = input("Telefon raqam: ")
        yangi = Odam(ism, login, parol, tel)
        self.xodimlar.append(yangi)
        cursor.execute("INSERT INTO xodimlar (ism, login, parol, tel) VALUES (%s, %s, %s, %s)", (ism, login, parol, tel))
        conn.commit()
        print(f"{ism} yangi sotuvchi sifatida qo'shildi.")

    def xaridor_qoshsish(self):
        print("\n=== Yangi xaridor ro'yxatdan o'tmoqda ===")
        name = input("Ism: ")
        login = input("Login: ")
        parol = input("Parol: ")
        tel = input("Telefon: ")
        balans = int(input("Balans: "))
        pin = input("PIN: ")
        raqam = input("Karta raqami: ")
        karta = Karta(name, tel, pin, balans, "faol", raqam)
        self.kartalar.append(karta)
        cursor.execute("insert into karta(name, tel, pin, balans, raqam) values ( %s, %s, %s, %s, %s)",
                       (name, tel, pin, balans, raqam))
        conn.commit()
        odam = Odam(name, login, parol, tel)
        self.foydalanuvchilar.append(odam)
        cursor.execute("insert into xaridor (name,login,parol,tel ) values (%s, %s, %s, %s)",
                       (name, login, parol, tel))
        conn.commit()
        print(f"{name} ro'yxatdan o'tdi!")


    def sotuvlar_royxati(self):
        print("\n===== Sotuvlar ro'yxati =====")
        xaridorlar = [x for x in self.foydalanuvchilar if x.oldim]
        if not xaridorlar:
            print("Hozircha hech kim xarid qilmagan.")
            return
        for idx, odam in enumerate(xaridorlar, start=1):
            umumiy = sum(i.narxi for i in odam.oldim)
            print(f"{idx}. {odam.name} — {umumiy} so'm")
        tanlov = input("\nQaysi xaridorni ko'rmoqchisiz (0 - orqaga): ")
        if tanlov.isdigit() and 1 <= int(tanlov) <= len(xaridorlar):
            tanlangan = xaridorlar[int(tanlov) - 1]
            tanlangan.xarid_tarixi()


cursor.execute("""
CREATE TABLE IF NOT EXISTS mahsulotlar(
    id SERIAL PRIMARY KEY,
    nomi VARCHAR(100),
    kg INT,
    narxi INT
);
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS xaridor(
    id serial primary key,
    name varchar(50),
    login VARCHAR(50),
    parol VARCHAR(50),
    tel VARCHAR(20)
);
""")

cursor.execute("""
create table if not exists karta(
    name varchar(50),
    tel varchar(20),
    pin varchar(10),
    balans int,
    holati varchar(10),
    raqam varchar(50)
);
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS xodimlar(
    id SERIAL PRIMARY KEY,
    ism VARCHAR(100),
    login VARCHAR(50),
    parol VARCHAR(50),
    tel VARCHAR(20)
);
""")

# 🔹 YANGI SAVATCHADA JADVAL
cursor.execute("""
CREATE TABLE IF NOT EXISTS savatchada(
    id SERIAL PRIMARY KEY,
    ismi VARCHAR(50),
    mahsulot_nomi VARCHAR(100),
    kg INT,
    narxi INT,
    jami INT
);
""")
conn.commit()

s = Market("A'lo Market", "Farg'ona")
sotuvchi1 = Odam("Sotuvchi1", "1111", "2222", "+998901112233")
xaridor1 = Odam("Samandar", "7777", "7777", "+998901234567")
xaridor2 = Odam("Kamronbek", "8888", "8888", "+998998765432")
karta1 = Karta("Samandar", "+998901234567", "0729", 500000, "faol", "1234567890123456")
karta2 = Karta("Kamronbek", "+998998765432", "0418", 600000, "faol", "9876543210987654")
xaridor1.karta.append(karta1)
xaridor2.karta.append(karta2)
s.xodimlar.append(sotuvchi1)
s.foydalanuvchilar.extend([xaridor1, xaridor2])

def hammasi():
    while True:
        print("\n=== Xush kelibsiz ===")
        print("1. Kirish")
        print("2. Ro'yxatdan o'tish")
        print("0. Chiqish")
        tanlov = input("Tanlang: ")
        if tanlov == "2":
            s.xaridor_qoshsish()

        elif tanlov == "1":
            while True:
                tur = input("\n1. Sotuvchi\n2. Xaridor\n0. Orqaga\nTanlang: ")
                if tur == "1":
                    login = input("Login: ")
                    parol = input("Parol: ")
                    foydalanuvchi = next((x for x in s.xodimlar if x.login == login and x.parol == parol), None)
                    if foydalanuvchi:
                        while True:
                            tanlov = input("\n1. Mahsulot qo'shish\n2. Mahsulotlarni ko'rish\n3. Mahsulotni tahrirlash\n4. Yangi sotuvchi qo'shish\n5. Sotuvlar ro'yxati\n0. Orqaga\nTanlang: ")
                            if tanlov == "1":
                                s.mahsulot_qoshish()
                            elif tanlov == "2":
                                s.mahsulot_korish()
                            elif tanlov == "3":
                                s.mahsulot_tahrirlash()
                            elif tanlov == "4":
                                s.sotuv_qoshish()
                            elif tanlov == "5":
                                s.sotuvlar_royxati()
                            elif tanlov == "0":
                                break
                elif tur == "2":
                    login = input("Login: ")
                    parol = input("Parol: ")
                    foydalanuvchi = next((x for x in s.foydalanuvchilar if x.login == login and x.parol == parol), None)
                    if foydalanuvchi:
                        karta = foydalanuvchi.karta[0]
                        while True:
                            print("\n1. Savatchaga mahsulot qo'shish\n2. Savatchani ko'rish\n3. Sotib olish\n0. Orqaga")
                            t = input("Tanlang: ")
                            if t == "1":
                                s.mahsulot_korish()
                                idx = input("Mahsulot raqami (0 - orqaga): ")
                                if idx == "0":
                                    continue
                                cursor.execute("SELECT * FROM mahsulotlar")
                                rows = cursor.fetchall()
                                if idx.isdigit() and 1 <= int(idx) <= len(rows):
                                    idx = int(idx) - 1
                                    mahsulot = rows[idx]
                                    g = int(input("Necha kg: "))
                                    if g <= mahsulot[2]:
                                        summa = g * mahsulot[3]
                                        foydalanuvchi.savatcha.append(Mahsulotlar(mahsulot[1], g, summa))

                                        # 🔹 SAVATCHADA JADVALGA QO‘SHISH
                                        cursor.execute(
                                            "INSERT INTO savatchada (ismi, mahsulot_nomi, kg, narxi, jami) VALUES (%s, %s, %s, %s, %s)",
                                            (foydalanuvchi.name, mahsulot[1], g, mahsulot[3], summa)
                                        )
                                        conn.commit()

                                        yangi_kg = mahsulot[2] - g
                                        if yangi_kg == 0:
                                            cursor.execute("DELETE FROM mahsulotlar WHERE id=%s", (mahsulot[0],))
                                        else:
                                            cursor.execute("UPDATE mahsulotlar SET kg=%s WHERE id=%s", (yangi_kg, mahsulot[0]))
                                        conn.commit()
                                        print("Savatchaga qo'shildi!")
                                    else:
                                        print("Bunday miqdor yo'q.")
                            elif t == "2":
                                foydalanuvchi.savatcha_k()
                            elif t == "3":
                                if not foydalanuvchi.savatcha:
                                    print("Savatcha bo'sh!")
                                    continue
                                umumiy = sum(i.narxi for i in foydalanuvchi.savatcha)
                                print(f"To'lov summasi: {umumiy} so'm")
                                pin = input("PIN kiriting: ")

                                if pin == karta.pin:
                                    if karta.balans >= umumiy:
                                        karta.balans -= umumiy
                                        s.market_balans += umumiy
                                        foydalanuvchi.oldim.extend(foydalanuvchi.savatcha)

                                        # 🔹 Savatchadagi mahsulotlarni DB dan o‘chiramiz
                                        cursor.execute("DELETE FROM savatchada WHERE ismi = %s", (foydalanuvchi.name,))
                                        conn.commit()

                                        foydalanuvchi.savatcha.clear()
                                        print(f"To'lov amalga oshirildi! Qolgan balans: {karta.balans} so'm")
                                    else:
                                        print("Balans yetarli emas!")
                                else:
                                    print("PIN noto'g'ri!")

                            elif t == "0":
                                break
        elif tanlov == "0":
            break

hammasi()
cursor.close()
conn.close()
