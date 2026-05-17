# REST Tamoyillaridan Foydalangan Holda Kengaytiriladigan va Samarali Veb-Xizmatlarni Loyihalash

REST (Representational State Transfer) — bu tarmoqqa ulangan ilovalarni loyihalash uchun arxitektura uslubidir. Ushbu hujjatda kengaytiriladigan (scalable) va samarali veb-xizmatlarni (RESTful API) yaratish bo'yicha eng yaxshi amaliyotlar keltirilgan.

## 1. RESTning Asosiy Tamoyillari

Samarali API yaratish uchun quyidagi asosiy REST tamoyillariga amal qilish kerak:

- **Mijoz-Server (Client-Server):** Mijoz va server o'rtasidagi vazifalar ajratilishi kerak. Mijoz foydalanuvchi interfeysi (UI) uchun, server esa ma'lumotlar bazasi va biznes mantiqi (logic) uchun javobgar bo'ladi.
- **Holatsizlik (Statelessness):** Har bir so'rov mijozdan serverga to'liq va mustaqil bo'lishi kerak. Server mijozning oldingi holati haqida hech qanday ma'lumotni saqlamasligi kerak. Autentifikatsiya ma'lumotlari (masalan, token) har bir so'rovda yuborilishi shart.
- **Keshlash (Cacheability):** Mijozlar yoki o'rtadagi serverlar javoblarni keshlay olishi kerak. Server o'z javobida bu ma'lumotni keshlash mumkinmi yoki yo'qligini aniq ko'rsatishi (masalan, `Cache-Control` headeri orqali) zarur.
- **Bir Xil Interfeys (Uniform Interface):** API interfeysi sodda va oldindan aytish mumkin bo'lishi kerak. Bu resurslarni URI orqali identifikatsiya qilishni o'z ichiga oladi.
- **Qatlamli Tizim (Layered System):** Mijoz odatda to'g'ridan-to'g'ri so'nggi server bilan bog'langanini yoki o'rtadagi (proxy, load balancer) server orqali bog'langanini bilmaydi. Bu tizimni kengaytirishda muhim rol o'ynaydi.

## 2. API Loyihalashning Eng Yaxshi Amaliyotlari (Best Practices)

### A. To'g'ri HTTP Metodlaridan Foydalanish
Operatsiyalarni bajarish uchun faqat bitta URL dan foydalanib, HTTP metodlarini o'zgartiring:
- `GET`: Resurs yoki resurslar ro'yxatini olish uchun (hech qanday ma'lumotni o'zgartirmaydi).
- `POST`: Yangi resurs yaratish uchun.
- `PUT`: Mavjud resursni to'liq yangilash uchun.
- `PATCH`: Mavjud resursni qisman yangilash uchun.
- `DELETE`: Resursni o'chirish uchun.

### B. Resurslarga Asoslangan URL Manzillar
URL manzillar harakatlarni (fe'llarni) emas, balki resurslarni (otlarni) ifodalashi kerak.
- ❌ Noto'g'ri: `/getUsers`, `/createUser`, `/deleteUser?id=1`
- ✅ To'g'ri: `/users` (GET barcha foydalanuvchilar, POST yangi foydalanuvchi), `/users/1` (GET bitta foydalanuvchi, DELETE foydalanuvchini o'chirish)

### C. Versiyalash (Versioning)
API kelajakda o'zgarishi mumkin, shuning uchun boshidan versiyalashni qo'shing. Bu eski mijozlar uchun API ni buzmaydi.
- Misol: `/api/v1/users` yoki `/api/v2/users`

### D. Paginatsiya, Filtrlash va Tartiblash
Katta miqdordagi ma'lumotlarni qaytarishda server va tarmoqni ortiqcha yuklamaslik uchun har doim paginatsiyadan foydalaning.
- Paginatsiya: `/users?page=2&limit=50`
- Filtrlash: `/users?role=admin&active=true`
- Tartiblash: `/users?sort=-createdAt` (kamayish tartibida)

### E. Aniq va To'g'ri HTTP Status Kodlarini Qaytarish
Mijozga nima yuz berganini aniq bildirish uchun tegishli HTTP status kodlarini ishlating:
- `200 OK`: Muvaffaqiyatli so'rov (GET, PUT, PATCH).
- `201 Created`: Yangi resurs muvaffaqiyatli yaratildi (POST).
- `204 No Content`: Muvaffaqiyatli bajarildi, lekin qaytariladigan ma'lumot yo'q (DELETE).
- `400 Bad Request`: Mijoz yuborgan ma'lumot noto'g'ri.
- `401 Unauthorized`: Autentifikatsiya qilinmagan.
- `403 Forbidden`: Mijoz so'ragan resursga ruxsati yo'q.
- `404 Not Found`: Resurs topilmadi.
- `500 Internal Server Error`: Serverda kutilmagan xatolik yuz berdi.

### F. JSON Formatidan Foydalanish
Ma'lumot almashish uchun standart sifatida JSON dan foydalaning. Request va Response da `Content-Type: application/json` headerini unutmang.

### G. Keshlashni (Caching) Sozlash
Samaradorlikni oshirish uchun ma'lumotlarni keshlash zarur. Kesh serverlarini (masalan, Redis) backend va ma'lumotlar bazasi o'rtasida ishlating. HTTP darajasida ETag va Cache-Control headerlaridan foydalaning.

### H. Xavfsizlik (Security)
- Har doim HTTPS dan foydalaning.
- API ni himoya qilish uchun OAuth2 yoki JWT (JSON Web Tokens) dan foydalaning.
- **Rate Limiting (So'rovlar sonini cheklash):** Bitta foydalanuvchi yoki IP adresdan keladigan so'rovlar sonini cheklang, bu DDoS hujumlari va API ni suiste'mol qilishning oldini oladi.
- Ma'lumotlar bazasiga yozishdan oldin barcha kiritilgan ma'lumotlarni (input validation) tekshiring.

## Xulosa
Kengaytiriladigan va samarali REST API yaratish faqat to'g'ri URL va HTTP metodlarini tanlashgina emas, balki xavfsizlik, keshlash, xatolarni to'g'ri boshqarish va kelajakdagi o'zgarishlarga moslashish imkoniyatlarini hisobga olishni talab qiladi. Ushbu tamoyillarga rioya qilish orqali siz yuqori yuklanishlarga bardosh bera oladigan barqaror tizimni qurishingiz mumkin.
