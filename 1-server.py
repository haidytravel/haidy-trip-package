"""Haidy Travel - trip package tool (single-file hosted build).

Trip text in, package out: poster, post, ad copy, quick replies, booking message,
quality score. Generated from the tested trip_package modules, embedded verbatim.
"""
import os
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent


# ---- load the embedded modules as real modules, in dependency order ----
_SOURCES = {
    'models': '"""Pydantic models: the contract every layer of the tool shares."""\nfrom __future__ import annotations\n\nfrom datetime import date, datetime\nfrom typing import Literal\n\nfrom pydantic import BaseModel, Field\n\n\nclass PickupPoint(BaseModel):\n    name: str\n    time: str = ""\n\n\nclass DepartureCity(BaseModel):\n    city: str\n    pickup_points: list[PickupPoint] = Field(default_factory=list)\n    gather_note: str | None = None\n\n\nclass PriceTier(BaseModel):\n    city: str\n    room: str\n    price: int = Field(gt=0)\n    old_price: int | None = None\n\n\nclass Photo(BaseModel):\n    filename: str\n    tags: list[str] = Field(default_factory=list)\n    path: str | None = None\n\n\nclass TripIn(BaseModel):\n    trip_name: str\n    hotel: str | None = None\n    hotel_stars: int | None = None\n    hotel_note: str | None = None\n    nights: int = 1\n    start_date: date\n    end_date: date | None = None\n    departures: list[DepartureCity] = Field(default_factory=list)\n    prices: list[PriceTier] = Field(default_factory=list)\n    includes: list[str] = Field(default_factory=list)\n    program: list[str] = Field(default_factory=list)\n    booking_phone: str = "01030494082"\n    deposit: int | None = None\n    seats_left: int | None = None\n    brand: str = "Haidy Travel"\n    photos: list[Photo] = Field(default_factory=list)\n    emoji: str | None = None\n    notes: str | None = None\n\n\nclass PostCopy(BaseModel):\n    hook: str\n    body: str\n    hashtags: list[str]\n    full_text: str\n\n\nclass AdCopy(BaseModel):\n    primary_text: str\n    headline: str = Field(max_length=40)\n    description: str = Field(max_length=30)\n    cta: str\n\n\nclass QuickReply(BaseModel):\n    shortcut: str\n    text: str\n\n\nclass QuickReplies(BaseModel):\n    replies: list[QuickReply]\n\n\nclass BookingMessage(BaseModel):\n    text: str\n\n\nclass PhotoPick(BaseModel):\n    filename: str\n    rank: int\n    reason: str\n    path: str | None = None\n\n\nclass PhotoOrder(BaseModel):\n    picks: list[PhotoPick]\n    skipped: list[PhotoPick]\n\n\nclass PosterSpec(BaseModel):\n    title: str\n    subtitle: str\n    date_line: str\n    price_line: str\n    footer: str\n    badge: str\n    brand: str\n\n\nclass ReviewIssue(BaseModel):\n    artifact: str\n    issue: str\n    severity: Literal["high", "medium", "low"]\n\n\nclass ReviewReport(BaseModel):\n    score: int = Field(ge=0, le=100)\n    issues: list[ReviewIssue]\n    summary: str\n\n\nclass Package(BaseModel):\n    id: str\n    created_at: datetime\n    trip: TripIn\n    post: PostCopy\n    ad: AdCopy\n    quick_replies: QuickReplies\n    booking_message: BookingMessage\n    photo_order: PhotoOrder\n    poster: PosterSpec\n    poster_url: str | None = None\n    review: ReviewReport | None = None\n    tool_trace: list[str] = Field(default_factory=list)\n',
    'copy_engine': '"""Deterministic Egyptian-Arabic copy engine.\n\nThis module is the "model" the agents run on: rule based, offline, free.\nSame trip in -> same package out, and every sentence is traceable to a field.\nThe wording follows the posts and quick replies Haidy Travel actually publishes.\n"""\nfrom __future__ import annotations\n\nfrom datetime import date\n\nfrom .models import (\n    AdCopy,\n    BookingMessage,\n    DepartureCity,\n    PhotoOrder,\n    PhotoPick,\n    PostCopy,\n    PosterSpec,\n    PriceTier,\n    QuickReplies,\n    QuickReply,\n    TripIn,\n)\n\nWEEKDAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]\nMONTHS = [\n    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",\n    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",\n]\nDEST_EMOJI = {\n    "بورسعيد": "🌊", "رشيد": "⛵", "إدفينا": "⛵", "أسوان": "🏛️",\n    "الأقصر": "🏛️", "الساحل": "🏖️", "شرم": "🐠", "دهب": "🏜️",\n    "الفيوم": "🌿", "العين السخنة": "🏖️", "مرسى مطروح": "🏖️",\n    "الإسكندرية": "🌊", "اسكندرية": "🌊", "سيناء": "⛰️",\n}\n\n\ndef _emoji(trip: TripIn) -> str:\n    if trip.emoji:\n        return trip.emoji\n    for key, value in DEST_EMOJI.items():\n        if key in trip.trip_name:\n            return value\n    return "✨"\n\n\ndef duration_phrase(nights: int) -> str:\n    if nights <= 0:\n        return "يوم واحد"\n    if nights == 1:\n        return "يومين بليلة"\n    if nights == 2:\n        return "3 أيام وليلتين"\n    return f"{nights + 1} أيام و{nights} ليالي"\n\n\ndef date_range(trip: TripIn) -> str:\n    start = trip.start_date\n    end = trip.end_date\n    wd = WEEKDAYS[start.weekday()]\n    if end is None or end == start:\n        return f"{wd} {start.day} {MONTHS[start.month - 1]}"\n    wd2 = WEEKDAYS[end.weekday()]\n    if start.month == end.month:\n        return f"{wd} و{wd2} {start.day} و{end.day} {MONTHS[start.month - 1]}"\n    return f"{wd} {start.day} {MONTHS[start.month - 1]} و{wd2} {end.day} {MONTHS[end.month - 1]}"\n\n\ndef short_dates(trip: TripIn) -> str:\n    start = trip.start_date\n    end = trip.end_date\n    if end is None or end == start:\n        return f"{start.day} {MONTHS[start.month - 1]}"\n    if start.month == end.month:\n        return f"{start.day}-{end.day} {MONTHS[start.month - 1]}"\n    return f"{start.day} {MONTHS[start.month - 1]} - {end.day} {MONTHS[end.month - 1]}"\n\n\ndef min_price(trip: TripIn) -> int:\n    return min((p.price for p in trip.prices), default=0)\n\n\ndef tiers_by_city(trip: TripIn) -> list[tuple[str, list[PriceTier]]]:\n    order = [d.city for d in trip.departures]\n    groups: dict[str, list[PriceTier]] = {}\n    for tier in trip.prices:\n        groups.setdefault(tier.city, []).append(tier)\n    ordered = [(city, groups.pop(city)) for city in order if city in groups]\n    ordered += list(groups.items())\n    return ordered\n\n\ndef pickup_line(city: DepartureCity) -> str:\n    parts = [f"{p.time} من {p.name}" if p.time else p.name for p in city.pickup_points]\n    if not parts:\n        return ""\n    return f"( تحرك من {city.city} - " + " - ".join(parts) + " )"\n\n\ndef hotel_line(trip: TripIn) -> str:\n    bits = ["🏨 الإقامة"]\n    if trip.hotel:\n        bits.append(f"بفندق {trip.hotel}")\n    if trip.hotel_stars:\n        bits.append(f"{trip.hotel_stars} نجوم")\n    line = " ".join(bits)\n    if trip.hotel_note:\n        line += f" {trip.hotel_note}"\n    return line if (trip.hotel or trip.hotel_note) else ""\n\n\ndef cities_phrase(trip: TripIn) -> str:\n    names = [d.city for d in trip.departures]\n    if not names:\n        return ""\n    return " و".join(names)\n\n\ndef build_post(trip: TripIn) -> PostCopy:\n    e = _emoji(trip)\n    price = min_price(trip)\n    hook = f"{e}✨ رحلة {trip.trip_name} {duration_phrase(trip.nights)} ✨{e}"\n    sub = f"{date_range(trip)} - بتبدأ من {price} جنيه للفرد!"\n    lines = [hook, sub]\n    if len(trip.departures) > 1:\n        lines.append(f"ومتاح من {cities_phrase(trip)} 🚌")\n    lines.append("")\n    hl = hotel_line(trip)\n    if hl:\n        lines += [hl, ""]\n    if trip.prices:\n        for city, tiers in tiers_by_city(trip):\n            lines.append(f"🌏 أسعار الفرد من {city}:")\n            dep = next((d for d in trip.departures if d.city == city), None)\n            if dep:\n                line = pickup_line(dep)\n                if dep.gather_note:\n                    line = f"( {dep.gather_note} )"\n                if line:\n                    lines.append(line)\n            for tier in tiers:\n                row = f"🔹 {tier.room}: {tier.price} جنيه"\n                if tier.old_price and tier.old_price > tier.price:\n                    row += f" بدل {tier.old_price}"\n                lines.append(row)\n            lines.append("")\n    if trip.includes:\n        lines.append("✅ السعر شامل: " + " + ".join(trip.includes))\n    if trip.program:\n        lines.append("🗓 البرنامج:")\n        lines += [f"• {item}" for item in trip.program]\n    if trip.seats_left:\n        lines += ["", f"💺 فاضل {trip.seats_left} مقاعد بس في الرحلة دي"]\n    lines += ["", f"📱 للحجز واتساب: {trip.booking_phone}"]\n    if trip.notes:\n        lines += ["", trip.notes]\n    body = "\\n".join(lines)\n    hashtags = ["#HaidyTravel", "#رحلات", f"#{trip.trip_name.replace(\' \', \'_\')}", "#مصر"]\n    return PostCopy(hook=f"{hook}\\n{sub}", body=body, hashtags=hashtags,\n                    full_text=body + "\\n\\n" + " ".join(hashtags))\n\n\ndef build_ad(trip: TripIn) -> AdCopy:\n    price = min_price(trip)\n    hotel = trip.hotel or ""\n    headline = f"رحلة {trip.trip_name} {short_dates(trip)}"[:40]\n    desc = f"من {price} جنيه" + (f" - {hotel}" if hotel else "")\n    primary = "\\n".join([\n        f"{_emoji(trip)} رحلة {trip.trip_name} {duration_phrase(trip.nights)} - {date_range(trip)}",\n        f"بتبدأ من {price} جنيه للفرد" + (f" - فندق {hotel}" if hotel else ""),\n        "",\n        (f"التحرك من {cities_phrase(trip)}. " if trip.departures else "")\n        + "السعر شامل الإقامة والانتقالات ذهاب وعودة والبرنامج.",\n        "ابعتلنا رسالة واتساب وقولنا عدد الأفراد، ونثبتلك المقعد.",\n    ])\n    return AdCopy(primary_text=primary, headline=headline, description=desc[:30],\n                  cta="أرسل رسالة واتساب")\n\n\ndef build_replies(trip: TripIn) -> QuickReplies:\n    price = min_price(trip)\n    hotel = f" في فندق {trip.hotel}" if trip.hotel else ""\n    cities = cities_phrase(trip)\n    replies = [\n        QuickReply(shortcut="سعر", text=(\n            f"أهلا بيك في {trip.brand} 🌹 رحلة {trip.trip_name} {duration_phrase(trip.nights)}"\n            f"{hotel}، والسعر بيبدأ من {price} جنيه للفرد شامل الإقامة والانتقالات. كام فرد هتكونوا؟")),\n        QuickReply(shortcut="تحرك", text=(\n            f"التحرك بيكون من {cities}. قولي حضرتك منين وأبعتلك مكان التجمع بالظبط."\n            if cities else "قولي حضرتك منين وأنا أبعتلك أقرب نقطة تحرك.")),\n        QuickReply(shortcut="حجز", text=(\n            f"تمام، عشان أثبتلك المقعد ابعتلي اسمك وعدد الأفراد"\n            + (f" وعربون {trip.deposit} جنيه فودافون كاش على {trip.booking_phone}" if trip.deposit\n               else f" وتحويل المبلغ على فودافون كاش {trip.booking_phone}")\n            + "، وأنا أأكدلك الحجز على طول.")),\n        QuickReply(shortcut="مقاعد", text=(\n            f"فاضل {trip.seats_left} مقاعد في رحلة {trip.trip_name} والحجز بيقفل قريب، لو حابب تثبت مكانك ابعتلي بياناتك دلوقتي."\n            if trip.seats_left else\n            f"العدد محدود في رحلة {trip.trip_name} والحجز بيقفل قبل الميعاد، لو حابب تثبت مكانك ابعتلي بياناتك دلوقتي.")),\n        QuickReply(shortcut="متابعة", text=(\n            f"أهلا بيك تاني، لسه متاح مكان في رحلة {trip.trip_name} لو حابب نثبتلك حجز؟")),\n        QuickReply(shortcut="برنامج", text=(\n            f"📍 برنامج رحلة {trip.trip_name} ({duration_phrase(trip.nights)}"\n            + (f" - فندق {trip.hotel}" if trip.hotel else "") + "):\\n"\n            + "\\n".join(f"{\'🌳⛴️🧂🏛️🐟🏞️🛍️🏖️🌙\'[0] if False else \'•\'} {item}" for item in trip.program)\n            + "\\nوالسعر شامل الإقامة والانتقالات ذهاب وعودة والبرنامج كله. تحب أبعتلك الأسعار بالتفصيل؟")),\n    ]\n    return QuickReplies(replies=replies)\n\n\ndef build_booking(trip: TripIn) -> BookingMessage:\n    price = min_price(trip)\n    points: list[str] = []\n    for dep in trip.departures:\n        for p in dep.pickup_points:\n            points.append(f"• {p.name} - {p.time}" if p.time else f"• {p.name}")\n    lines = [\n        "🌸🚌 عرض خاص - تأكيد حجز 🚌🌸",\n        f"رحلة {trip.trip_name} - {date_range(trip)}",\n        f"🔥 سعر العرض: {price} جنيه للفرد" + (f" - الأماكن محدودة" if trip.seats_left else ""),\n        "",\n        "أهلًا وسهلًا بحضرتك ❤️",\n        f"يسعدنا انضمامك لرحلات {trip.brand}، ونتمنى لك يوم جميل مليان فرحة وأحلى الذكريات 😍",\n        "",\n        "💰 لتأكيد الحجز:",\n        f"حوّل {price} جنيه للفرد على فودافون كاش:",\n        f"📱 {trip.booking_phone}",\n    ]\n    if trip.deposit:\n        lines.append(f"أو عربون {trip.deposit} جنيه لتثبيت المقعد، والباقي قبل الرحلة.")\n    lines += [\n        "",\n        "✅ بعد التحويل ابعت:",\n        "1️⃣ صورة التحويل",\n        "2️⃣ رقمين للتواصل مع حضرتك",\n        "3️⃣ مكان التجمع المناسب لك 👇",\n        "",\n        "📍 أماكن ومواعيد التجمع:",\n    ]\n    lines += points or ["• هنتواصل مع حضرتك لتحديد مكان التجمع"]\n    lines += [\n        "",\n        "📩 هنتواصل مع حضرتك لتأكيد التفاصيل قبل الرحلة إن شاء الله.",\n        "",\n        "شكرًا لثقتك ❤️🌹",\n    ]\n    return BookingMessage(text="\\n".join(lines))\n\n\nPHOTO_RULES: list[tuple[tuple[str, ...], float, str]] = [\n    (("sea_view", "balcony", "بلكونة", "بحر", "hero"), 5.0,\n     "أقوى صورة: منظر البحر من البلكونة، دي اللي تظهر في الفيد والإعلان"),\n    (("landmark", "معلم", "قناة", "مسلة", "ميدان"), 4.0,\n     "معلم بيأكد اسم الرحلة وإن الناس في المكان فعلًا"),\n    (("beach_night", "night", "ليل", "سهرة"), 3.5,\n     "بتبيع الأجواء والسهرة مش بس المكان"),\n    (("lobby", "لوبي", "استقبال"), 3.0,\n     "بتثبت كلامك عن مستوى الفندق"),\n    (("room", "غرفة", "أوضة"), 2.5,\n     "بتوري الناس هما هيدفعوا في إيه"),\n    (("pool", "حمام سباحة", "بسين"), 2.0, "إضافة حلوة لو المكان فيه بسين"),\n    (("food", "أكل", "فطار"), 1.5, "تفصيلة بتقرّب الرحلة"),\n    (("screenshot", "سكرين", "فيسبوك"), -6.0,\n     "سكرين شوت من فيسبوك: فيها إطار اللايك والكومنت وجودتها ضعيفة في الإعلان"),\n    (("dark", "ضلمة", "بلور", "blurry", "مهزوزة"), -3.0, "ضلمة أو مش واضحة"),\n]\n\n\ndef build_photo_order(trip: TripIn) -> PhotoOrder:\n    scored = []\n    for photo in trip.photos:\n        tags = {t.strip().lower() for t in photo.tags}\n        tags.add(photo.filename.lower())\n        best = (0.0, "مفيش وسم واضح، بتتحط في الآخر")\n        for keys, weight, reason in PHOTO_RULES:\n            if any(k.lower() in tag for k in keys for tag in tags):\n                if weight > best[0] or (weight < 0 and best[0] >= 0):\n                    if weight < 0:\n                        best = (weight, reason)\n                    elif best[0] >= 0:\n                        best = (max(best[0], weight), reason if weight >= best[0] else best[1])\n        scored.append((photo.filename, best[0], best[1], photo.path))\n    scored.sort(key=lambda row: row[1], reverse=True)\n    keep = [row for row in scored if row[1] > 0][:5]\n    drop = [row for row in scored if row[1] <= 0]\n    picks = [PhotoPick(filename=f, rank=i + 1, reason=r, path=p) for i, (f, _s, r, p) in enumerate(keep)]\n    skipped = [PhotoPick(filename=f, rank=0, reason=r, path=p) for f, _s, r, p in drop]\n    return PhotoOrder(picks=picks, skipped=skipped)\n\n\ndef build_poster(trip: TripIn) -> PosterSpec:\n    price = min_price(trip)\n    stars = f"{trip.hotel_stars} نجوم" if trip.hotel_stars else ""\n    subtitle = " ".join(x for x in [trip.hotel, stars, trip.hotel_note] if x)\n    return PosterSpec(\n        title=f"رحلة {trip.trip_name}",\n        subtitle=subtitle or "رحلات Haidy Travel",\n        date_line=date_range(trip),\n        price_line=f"تبدأ من {price} جنيه للفرد",\n        footer=f"للحجز واتساب {trip.booking_phone}",\n        badge=duration_phrase(trip.nights),\n        brand=trip.brand,\n    )\n',
    'intake': '"""Chat intake: turn a free-form Arabic trip message into a TripIn, and ask only for what is missing."""\nfrom __future__ import annotations\n\nimport re\nfrom dataclasses import dataclass, field\nfrom datetime import date\n\nfrom .models import DepartureCity, PickupPoint, PriceTier, TripIn\n\nMONTHS = {\n    "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4, "مايو": 5, "يونيو": 6,\n    "يوليو": 7, "أغسطس": 8, "اغسطس": 8, "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10,\n    "نوفمبر": 11, "ديسمبر": 12,\n}\nCITY_WORDS = ["القاهرة", "القاهره", "الإسكندرية", "الاسكندرية", "اسكندرية", "إسكندرية",\n              "اسكندريه", "الإسكندريه", "المنصورة", "المنصوره", "منصورة",\n              "طنطا", "الزقازيق", "دمياط"]\nCITY_FIX = {"القاهره": "القاهرة", "الاسكندرية": "الإسكندرية", "اسكندرية": "الإسكندرية",\n            "إسكندرية": "الإسكندرية", "اسكندريه": "الإسكندرية", "الإسكندريه": "الإسكندرية",\n            "المنصوره": "المنصورة", "منصورة": "المنصورة"}\nARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")\n\n\n@dataclass\nclass Parsed:\n    trip_name: str | None = None\n    hotel: str | None = None\n    stars: int | None = None\n    nights: int | None = None\n    start: date | None = None\n    end: date | None = None\n    cities: list[str] = field(default_factory=list)\n    pickup: dict[str, list[PickupPoint]] = field(default_factory=dict)\n    gather_note: dict[str, str] = field(default_factory=dict)\n    tiers: list[PriceTier] = field(default_factory=list)\n    includes: list[str] = field(default_factory=list)\n    program: list[str] = field(default_factory=list)\n    phone: str | None = None\n    missing: list[str] = field(default_factory=list)\n\n    @property\n    def questions(self) -> list[str]:\n        q = {\n            "trip_name": "الرحلة رايحة فين؟",\n            "start": "تاريخ التحرك يوم كام؟",\n            "price": "السعر للفرد يبدأ من كام؟",\n            "hotel": "الإقامة في فندق إيه؟ (أو قول «من غير فندق» لو يوم واحد)",\n            "cities": "التحرك من أنهي مدن؟",\n            "prices_city": "الأسعار دي تبع أنهي مدينة؟",\n        }\n        return [q[m] for m in self.missing if m in q]\n\n\ndef _next_date(month: int, day: int, today: date) -> date:\n    year = today.year if (month, day) >= (today.month, today.day) else today.year + 1\n    return date(year, month, day)\n\n\n\ndef _norm_room(room: str) -> str:\n    room = re.sub(r"^[^\\w\\u0600-\\u06FF]+", "", room).strip()\n    room = re.sub(r"^الغرفة\\s+|^غرفة\\s+", "", room)\n    room = re.sub(r"^ال", "", room)\n    room = room.replace("دوبل", "دبل")\n    room = room.replace("ترابيل", "تريبل").replace("تربل", "تريبل").replace("سنقل", "سنجل")\n    return room.strip()\n    return room\n\ndef parse_message(text: str, today: date | None = None) -> Parsed:\n    today = today or date.today()\n    raw = text.translate(ARABIC_DIGITS)\n    p = Parsed()\n\n    m = re.search(r"رحل[ةه]\\s+([\\u0600-\\u06FF]+(?:\\s+[\\u0600-\\u06FF]+)?)", raw)\n    if m:\n        words = [w for w in m.group(1).split() if w not in ("يومين", "يوم", "بليلة", "من")]\n        p.trip_name = " ".join(words[:2]).strip(" ✨🌊🏨-—:")\n\n    m = re.search(r"فندق\\s+([^\\n(),،(]{3,40})", raw)\n    if m:\n        name = re.split(r"\\d\\s*نجوم|غرف|غرفه|أو\\s|او\\s", m.group(1))[0]\n        p.hotel = " ".join(name.split()[:3]).strip(" ✨🌊🏨-—:.")\n    m = re.search(r"(\\d)\\s*(?:نجوم|نجمه|نجمة)", raw)\n    if m:\n        p.stars = int(m.group(1))\n\n    if "يومين بليلة" in raw or "يومين وليلة" in raw or "يومين بليله" in raw:\n        p.nights = 1\n    else:\n        m = re.search(r"(\\d)\\s*(?:أيام|ايام)\\s*/\\s*(\\d)?\\s*(?:ليلة|ليله|ليالي)", raw)\n        if m:\n            p.nights = int(m.group(2) or 1)\n        elif "يوم واحد" in raw:\n            p.nights = 0\n\n    m = re.search(r"(\\d{1,2})\\s*/\\s*(\\d{1,2})", raw)\n    if m:\n        a, b = int(m.group(1)), int(m.group(2))\n        month, day = (a, b) if a <= 12 else (b, a)\n        p.start = _next_date(month, day, today)\n        p.end = date.fromordinal(p.start.toordinal() + max(p.nights or 0, 0))\n    else:\n        m = re.search(r"(\\d{1,2})\\s*(?:و\\s*\\d{1,2}\\s*)?(" + "|".join(MONTHS) + ")", raw)\n        if m:\n            p.start = _next_date(MONTHS[m.group(2)], int(m.group(1)), today)\n            p.end = date.fromordinal(p.start.toordinal() + max(p.nights or 0, 0))\n\n    for word in CITY_WORDS:\n        city = CITY_FIX.get(word, word)\n        if word in raw and city not in p.cities:\n            p.cities.append(city)\n\n    for line in raw.splitlines():\n        if "تحرك" in line:\n            city = next((CITY_FIX.get(c, c) for c in CITY_WORDS if c in line), None)\n            if city:\n                p.cities = p.cities or [city]\n                points = []\n                for chunk in line.strip("() ").split("-"):\n                    chunk = chunk.strip()\n                    tm = re.search(r"(\\d{1,2}[:.]\\d{2})", chunk)\n                    if tm:\n                        name = re.sub(r"\\d{1,2}[:.]\\d{2}", "", chunk)\n                        name = re.sub(r"^\\s*(من|تحرك|تجمع)\\s+", "", name).strip(" ()")\n                        points.append(PickupPoint(name=name or "نقطة التحرك", time=tm.group(1)))\n                if points:\n                    p.pickup.setdefault(city, points)\n\n    # --- price tiers, attributed by position, not by reading order ---\n    mentions = []\n    for word in CITY_WORDS:\n        city = CITY_FIX.get(word, word)\n        for hit in re.finditer(re.escape(word), raw):\n            mentions.append((hit.start(), city))\n    mentions.sort()\n\n    tier_patterns = [\n        re.compile(r"^[^\\w\\u0600-\\u06FF]*([\\u0600-\\u06FF\\w()\\u00A0 ]+?)\\s*:\\s*(\\d{3,5})\\s*جنيه(?:\\s*بدل\\s*(\\d{3,5}))?", re.M),\n        re.compile(r"(سويت|تريبل|دبل|سنجل|غرفة\\s+[\\u0600-\\u06FF]+)\\s+(?:جنيه\\s+)?(\\d{3,5})\\s*جنيه(?:\\s*بدل\\s*(\\d{3,5}))?"),\n        re.compile(r"(سويت|تريبل|ترابيل|تربل|دوبل|دبل|سنجل|سنقل)\\s+(\\d{3,5})(?![\\d\\u0621-\\u064A])"),\n        re.compile(r"^[^\\w\\u0600-\\u06FF]*([\\u0600-\\u06FF\\w()\\u00A0 ]+?)\\s*:\\s*(\\d{3,5})(?![\\d\\u0621-\\u064A])", re.M),\n    ]\n    found: list[tuple[int, str, int, int | None]] = []\n    for pattern in tier_patterns:\n        for m in pattern.finditer(raw):\n            room = re.sub(r"[🔹•]", "", m.group(1)).strip(" -–")\n            if not room or any(x in room for x in ("السعر", "شامل", "البرنامج")):\n                continue\n            if any(abs(m.start() - f[0]) < 3 for f in found):\n                continue\n            old = m.group(3) if (m.re.groups or 0) >= 3 else None\n            found.append((m.start(), room, int(m.group(2)), int(old) if old else None))\n    found.sort()\n\n    # bare lines: "التريبل 1500" / "الغرفة الدوبل 1550" - room then price, no unit, no colon\n    for line in raw.splitlines():\n        bare = re.match(r"^[^\\w\\u0600-\\u06FF]*(?:الغرفة\\s+)?(?:ال)?(تريبل|ترابيل|تربل|دوبل|دبل|سنجل|سنقل|سويت)\\s+(\\d{3,5})\\s*$",\n                        line.strip())\n        if bare:\n            found.append((raw.find(line), _norm_room(bare.group(1)), int(bare.group(2)), None))\n\n    if not found:\n        single = re.search(r"(?:سعر|السعر|تبدأ من|يبدأ من|من)\\s*(?:الفرد|للفرد|للشخص)?\\s*(\\d{3,5})\\s*(?:جنيه|ج)?", raw)\n        if single:\n            found.append((single.start(), "للفرد", int(single.group(1)), None))\n\n    found.sort()\n    seen: set[tuple[str, int]] = set()\n    deduped = []\n    for item in found:\n        key = (_norm_room(item[1]), item[2])\n        if key in seen:\n            continue\n        seen.add(key)\n        deduped.append(item)\n    found = deduped\n    ambiguous = False\n    for pos, room, price, old in found:\n        before = [mm for mm in mentions if mm[0] < pos]\n        if not before:\n            city = p.cities[0] if p.cities else "القاهرة"\n        else:\n            city = before[-1][1]\n            gap = pos - before[-1][0]\n            recent = [mm for mm in before if pos - mm[0] <= 15]\n            if gap > 250 or len({mm[1] for mm in recent}) > 1:\n                ambiguous = True\n        p.tiers.append(PriceTier(city=city, room=room, price=price, old_price=old))\n    if ambiguous and len(p.cities) > 1:\n        p.missing.append("prices_city")\n\n    # --- includes + program, from the spoken or bulleted text ---\n    flat = " ".join(raw.split())\n    inc = re.search(r"شامل\\s+([^.]{3,120})", flat)\n    if inc:\n        cut = re.split(r"البرنامج|رقم الحجز|فاضل|ومعانا|والمعانا", inc.group(1))[0]\n        items = [i.strip(" .،") for i in re.split(r"\\s+و|،|,", cut)]\n        p.includes = [i for i in items if 2 < len(i) < 30][:6]\n\n    CONNECTORS = r"(?:وكمان|وبعدين|وكذلك|ومعانا|والمعانا|وبعد كده|ثم|والبرنامج فيه|البرنامج فيه|البرنامج)"\n    has_bullets = any(line.strip()[:1] in "🌳⛴🧂🏛🐟🏞🛍🏖🌙📍🎁" for line in raw.splitlines())\n    prog_src = ""\n    pm = None if has_bullets else re.search(CONNECTORS + r"\\s*(.+)$", flat)\n    if pm:\n        prog_src = pm.group(1)\n    prog_src = re.split(r"رقم الحجز|فاضل|ومعانا|والباقي|والسعر شامل|سعر الفرد|سعر الرحلة|السعر", prog_src)[0]\n    if prog_src:\n        for item in re.split(r"\\s+و(?=[\\u0600-\\u06FF])|،|,|\\s*[-–—]\\s*", prog_src):\n            item = re.sub(r"^(البرنامج فيه|والبرنامج فيه|البرنامج|فيه)\\s*:?\\s*", "", item.strip(" .،:✨🌊😍"))\n            if 3 < len(item) < 60 and not any(b in item for b in\n                    ("شامل", "السعر", "مقاعد", "الحجز", "فاضل", "جنيه", "نجوم")):\n                p.program.append(item)\n    for line in raw.splitlines():\n        stripped = line.strip()\n        if stripped[:1] in "🌳⛴🧂🏛🐟🏞🛍🏖🌙📍🎁":\n            item = re.sub(r"^[^\\w\\u0600-\\u06FF]+", "", stripped).strip(" ✨🌊😍")\n            bad = ("رحلة", "البرنامج", "الإقامة", "اسعار", "أسعار", "السعر", "شامل")\n            if 3 < len(item) < 60 and not any(b in item for b in bad) and item not in p.program:\n                p.program.append(item)\n\n    if p.nights is None:\n        p.nights = 1 if p.hotel else 0\n    if "يوم واحد" in raw and not p.hotel:\n        p.nights = 0\n\n    m = re.search(r"(01\\d{9})", raw)\n    if m:\n        p.phone = m.group(1)\n\n    if not p.trip_name:\n        for line in raw.splitlines():\n            word = line.strip().split()[0] if line.strip() else ""\n            if len(word) > 2 and not word.isdigit() and word not in CITY_WORDS:\n                p.trip_name = word\n                break\n    if not p.trip_name:\n        p.missing.append("trip_name")\n    if not p.start:\n        p.missing.append("start")\n    if not p.tiers:\n        p.missing.append("price")\n    if not p.hotel and (p.nights or 0) > 0:\n        p.missing.append("hotel")\n    if not p.cities:\n        p.missing.append("cities")\n    return p\n\n\ndef to_trip(p: Parsed, phone: str = "01030494082") -> TripIn:\n    """Build a TripIn from what we parsed. Defaults are Haidy\'s own, never invented policy."""\n    cities = p.cities or ["القاهرة"]\n    return TripIn(\n        trip_name=p.trip_name or "",\n        hotel=p.hotel,\n        hotel_stars=p.stars,\n        nights=p.nights if p.nights is not None else 1,\n        start_date=p.start or date.today(),\n        end_date=p.end,\n        departures=[DepartureCity(city=c, pickup_points=p.pickup.get(c, [])) for c in cities],\n        prices=p.tiers,\n        includes=p.includes or (["الإقامة بالفندق", "الانتقالات ذهاب وعودة", "البرنامج السياحي كامل"]\n                                if (p.nights or 0) > 0 else ["الانتقالات ذهاب وعودة", "البرنامج السياحي"]),\n        program=p.program,\n        booking_phone=p.phone or phone,\n        deposit=100,\n    )\n',
    'poster': '"""Poster renderer: 1080x1350 PNG.\n\nArabic text is drawn with libraqm (Pillow) when it is available, which does the\nshaping and the bidi ordering itself. On a machine without raqm we fall back to\narabic-reshaper + python-bidi, so the poster never prints disconnected letters.\n"""\nfrom __future__ import annotations\n\nfrom pathlib import Path\n\nimport arabic_reshaper\nfrom bidi.algorithm import get_display\nfrom PIL import Image, ImageDraw, ImageFont, features\n\nfrom .models import PosterSpec\n\nW, H = 1080, 1350\nASSETS = Path(__file__).resolve().parent.parent / "assets"\nNAVY = (8, 22, 44)\nGOLD = (240, 180, 60)\nWHITE = (255, 255, 255)\nHAS_RAQM = bool(features.check("raqm"))\nRTL = {"direction": "rtl", "language": "ar"} if HAS_RAQM else {}\n\n\ndef ar(text: str) -> str:\n    return text if HAS_RAQM else get_display(arabic_reshaper.reshape(text))\n\n\ndef _font(name: str, size: int) -> ImageFont.FreeTypeFont:\n    return ImageFont.truetype(str(ASSETS / name), size)\n\n\ndef _len(draw: ImageDraw.ImageDraw, text: str, font) -> float:\n    return draw.textlength(ar(text), font=font, **RTL)\n\n\ndef _fit(draw: ImageDraw.ImageDraw, text: str, name: str, size: int, max_w: int, floor: int = 28):\n    while size > floor:\n        font = _font(name, size)\n        if _len(draw, text, font) <= max_w:\n            return font\n        size -= 4\n    return _font(name, floor)\n\n\ndef _background(photo: Path | None) -> Image.Image:\n    if photo and Path(photo).exists():\n        base = Image.open(photo).convert("RGB")\n        scale = max(W / base.width, H / base.height)\n        base = base.resize((int(base.width * scale) + 1, int(base.height * scale) + 1))\n        left = (base.width - W) // 2\n        top = (base.height - H) // 2\n        bg = base.crop((left, top, left + W, top + H))\n        scrim = Image.new("L", (W, H), 0)\n        sd = ImageDraw.Draw(scrim)\n        for y in range(H):\n            t = y / H\n            sd.line([(0, y), (W, y)], fill=int(255 * max(0.0, (t - 0.28) / 0.72) ** 1.15 * 0.95))\n        return Image.composite(Image.new("RGB", (W, H), NAVY), bg, scrim)\n    bg = Image.new("RGB", (W, H))\n    d = ImageDraw.Draw(bg)\n    top_c, bot_c = (13, 110, 140), (5, 20, 40)\n    for y in range(H):\n        t = y / H\n        d.line([(0, y), (W, y)], fill=tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * t) for i in range(3)))\n    return bg\n\n\ndef render_poster(spec: PosterSpec, out_path: Path, photo: Path | None = None) -> Path:\n    out_path = Path(out_path)\n    out_path.parent.mkdir(parents=True, exist_ok=True)\n    bg = _background(photo)\n    draw = ImageDraw.Draw(bg, "RGBA")\n\n    draw.text((60, 58), spec.brand.upper(), font=_font("Tajawal-Bold.ttf", 46), fill=WHITE)\n    draw.text((62, 114), ar("رحلات داخل مصر"), font=_font("Tajawal-Bold.ttf", 30),\n              fill=(255, 255, 255, 215), **RTL)\n\n    badge_font = _font("Tajawal-Bold.ttf", 34)\n    bw = _len(draw, spec.badge, badge_font)\n    bx1 = W - 60 - bw - 56\n    draw.rounded_rectangle([bx1, 56, W - 60, 130], radius=37, fill=(240, 180, 60, 238))\n    draw.text(((bx1 + W - 60) / 2, 93), ar(spec.badge), font=badge_font, fill=NAVY, anchor="mm", **RTL)\n\n    title_font = _fit(draw, spec.title, "Tajawal-Bold.ttf", 118, W - 140, 62)\n    draw.text((W / 2, 690), ar(spec.title), font=title_font, fill=WHITE, anchor="mm", **RTL)\n\n    sub_font = _fit(draw, spec.subtitle, "Tajawal-Bold.ttf", 54, W - 180, 30)\n    draw.text((W / 2, 812), ar(spec.subtitle), font=sub_font, fill=(236, 244, 255), anchor="mm", **RTL)\n\n    draw.line([(W / 2 - 90, 872), (W / 2 + 90, 872)], fill=GOLD, width=6)\n\n    date_font = _fit(draw, spec.date_line, "Tajawal-Bold.ttf", 62, W - 160, 32)\n    draw.text((W / 2, 936), ar(spec.date_line), font=date_font, fill=WHITE, anchor="mm", **RTL)\n\n    price_font = _fit(draw, spec.price_line, "Tajawal-Bold.ttf", 64, W - 280, 34)\n    pw = _len(draw, spec.price_line, price_font)\n    px1, py1 = (W - pw) / 2 - 48, 1002\n    draw.rounded_rectangle([px1, py1, px1 + pw + 96, py1 + 106], radius=24, fill=(240, 180, 60, 246))\n    draw.text((W / 2, py1 + 53), ar(spec.price_line), font=price_font, fill=NAVY, anchor="mm", **RTL)\n\n    draw.rectangle([0, H - 132, W, H], fill=(6, 16, 34, 240))\n    foot_font = _fit(draw, spec.footer, "Tajawal-Bold.ttf", 46, W - 120, 26)\n    draw.text((W / 2, H - 66), ar(spec.footer), font=foot_font, fill=WHITE, anchor="mm", **RTL)\n\n    bg.save(out_path, "PNG")\n    return out_path\n',
    'review': '"""Rule based quality gate for a generated package."""\nfrom __future__ import annotations\n\nfrom .copy_engine import min_price\nfrom .models import Package, ReviewIssue, ReviewReport\n\nWEIGHTS = {"high": 30, "medium": 12, "low": 5}\n\n\ndef review_package(pkg: Package) -> ReviewReport:\n    issues: list[ReviewIssue] = []\n    price = str(min_price(pkg.trip))\n    phone = pkg.trip.booking_phone\n    all_text = " ".join([\n        pkg.post.full_text, pkg.ad.primary_text, pkg.booking_message.text,\n        " ".join(r.text for r in pkg.quick_replies.replies),\n    ])\n\n    if price not in pkg.post.hook:\n        issues.append(ReviewIssue(artifact="post", severity="high",\n                                  issue="السعر مش في أول سطرين، وهما اللي بيظهروا قبل «عرض المزيد»"))\n    if phone not in pkg.booking_message.text:\n        issues.append(ReviewIssue(artifact="booking", severity="high",\n                                  issue="رقم فودافون كاش مش في رسالة الحجز"))\n    if phone not in pkg.post.full_text:\n        issues.append(ReviewIssue(artifact="post", severity="medium",\n                                  issue="رقم الحجز مش في البوست"))\n    if "برنسيس" in all_text:\n        issues.append(ReviewIssue(artifact="all", severity="high",\n                                  issue="الاسم القديم «برنسيس» لسه موجود، لازم يتشال"))\n    if len(pkg.ad.headline) > 40:\n        issues.append(ReviewIssue(artifact="ad", severity="medium",\n                                  issue="عنوان الإعلان أطول من 40 حرف"))\n    if len(pkg.ad.description) > 30:\n        issues.append(ReviewIssue(artifact="ad", severity="medium",\n                                  issue="وصف الإعلان أطول من 30 حرف"))\n    if not pkg.photo_order.picks:\n        issues.append(ReviewIssue(artifact="photos", severity="low",\n                                  issue="مفيش صور متاحة، البوستر هيطلع بخلفية لون بس"))\n    if pkg.trip.seats_left is None:\n        issues.append(ReviewIssue(artifact="post", severity="low",\n                                  issue="مفيش عدد مقاعد، والندرة بتحسم قرار الحجز"))\n    if pkg.trip.deposit is None:\n        issues.append(ReviewIssue(artifact="booking", severity="low",\n                                  issue="مفيش مبلغ عربون، فالحجز مش مربوط بدفعة صغيرة"))\n\n    score = max(0, 100 - sum(WEIGHTS[i.severity] for i in issues))\n    summary = ("الباكدج جاهز للنشر." if not issues\n               else f"{len(issues)} ملاحظة قبل النشر، أعلاها {sum(1 for i in issues if i.severity == \'high\')} خطيرة.")\n    return ReviewReport(score=score, issues=issues, summary=summary)\n',
    'agents': '"""Pydantic AI agents.\n\nThe model behind them is a local, deterministic composer (no API key, no cost):\npydantic-ai still gives us typed outputs, retries and output validators, which is\nexactly what we need to guarantee the copy obeys the rules before it ships.\n"""\nfrom __future__ import annotations\n\nfrom typing import Any\n\nfrom pydantic_ai import Agent, ModelRetry, RunContext\nfrom pydantic_ai.messages import ModelResponse, ToolCallPart\nfrom pydantic_ai.models.function import AgentInfo, FunctionModel\n\nfrom . import copy_engine, review\nfrom .models import BookingMessage, Package, PostCopy, ReviewReport, TripIn\n\n\ndef _trip_from_prompt(messages: list[Any], model_cls=TripIn):\n    for message in reversed(messages):\n        for part in getattr(message, "parts", []):\n            content = getattr(part, "content", None)\n            if isinstance(content, str) and content.strip().startswith("{"):\n                try:\n                    return model_cls.model_validate_json(content)\n                except Exception:\n                    continue\n    raise ValueError("prompt did not carry a JSON payload")\n\n\ndef _output_tool(info: AgentInfo) -> str:\n    tools = getattr(info, "output_tools", None) or []\n    return tools[0].name if tools else "final_result"\n\n\ndef _local_model(builder, model_cls=TripIn):\n    def run(messages: list[Any], info: AgentInfo) -> ModelResponse:\n        payload = builder(_trip_from_prompt(messages, model_cls)).model_dump(mode="json")\n        return ModelResponse(parts=[ToolCallPart(_output_tool(info), payload)])\n\n    return FunctionModel(run, model_name="local-copy-engine")\n\n\npost_agent = Agent(\n    _local_model(copy_engine.build_post),\n    output_type=PostCopy,\n    deps_type=TripIn,\n    name="post_writer",\n    instructions="اكتب بوست فيسبوك لرحلة Haidy Travel بالعامية المصرية: أول سطرين فيهم التاريخ والسعر.",\n    retries=2,\n)\n\n\n@post_agent.output_validator\ndef _post_rules(ctx: RunContext[TripIn], data: PostCopy) -> PostCopy:\n    price = str(copy_engine.min_price(ctx.deps))\n    if price not in data.hook:\n        raise ModelRetry("السعر لازم يبقى في أول سطرين من البوست")\n    if copy_engine.date_range(ctx.deps) not in data.hook:\n        raise ModelRetry("التاريخ لازم يبقى في أول سطرين من البوست")\n    if "برنسيس" in data.full_text:\n        raise ModelRetry("الاسم القديم برنسيس ممنوع")\n    return data\n\n\nbooking_agent = Agent(\n    _local_model(copy_engine.build_booking),\n    output_type=BookingMessage,\n    deps_type=TripIn,\n    name="booking_writer",\n    instructions="اكتب رسالة تأكيد الحجز بأسلوب العرض الخاص، فيها المبلغ ورقم فودافون كاش ونقاط التجمع.",\n    retries=2,\n)\n\n\n@booking_agent.output_validator\ndef _booking_rules(ctx: RunContext[TripIn], data: BookingMessage) -> BookingMessage:\n    if ctx.deps.booking_phone not in data.text:\n        raise ModelRetry("رقم فودافون كاش لازم يبقى في رسالة الحجز")\n    if str(copy_engine.min_price(ctx.deps)) not in data.text:\n        raise ModelRetry("المبلغ لازم يبقى في رسالة الحجز")\n    return data\n\n\nreview_agent = Agent(\n    _local_model(lambda pkg: review.review_package(pkg), Package),\n    output_type=ReviewReport,\n    name="quality_gate",\n    instructions="راجع الباكدج كله قبل النشر: السعر في الهوك، الرقم في رسالة الحجز، الاسم الصح، حدود الإعلان.",\n)\n\n\nasync def write_post(trip: TripIn) -> PostCopy:\n    result = await post_agent.run(trip.model_dump_json(), deps=trip)\n    return result.output\n\n\nasync def write_booking(trip: TripIn) -> BookingMessage:\n    result = await booking_agent.run(trip.model_dump_json(), deps=trip)\n    return result.output\n\n\nasync def run_review(pkg: Package) -> ReviewReport:\n    result = await review_agent.run(pkg.model_dump_json())\n    return result.output\n',
    'chains': '"""LangChain layer: prompt templates, LCEL composition and typed output parsers.\n\nEach chain is a real LCEL pipeline: ChatPromptTemplate -> RunnableLambda (the local\ncomposer) -> PydanticOutputParser, so every artifact is parsed and validated against\nits Pydantic schema before it reaches the package.\n"""\nfrom __future__ import annotations\n\nfrom langchain_core.output_parsers import PydanticOutputParser, StrOutputParser\nfrom langchain_core.prompts import ChatPromptTemplate\nfrom langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough\n\nfrom . import copy_engine\nfrom .models import AdCopy, PhotoOrder, QuickReplies, TripIn\n\nAD_PROMPT = ChatPromptTemplate.from_messages([\n    ("system",\n     "انت مسؤول إعلانات في Haidy Travel. اكتب نص إعلان فيسبوك هدفه رسايل واتساب: "\n     "عنوان 40 حرف بالكتير، وصف 30 حرف بالكتير، وأول سطرين فيهم التاريخ والسعر.\\n{format_instructions}"),\n    ("human", "{trip_json}"),\n])\n\nREPLIES_PROMPT = ChatPromptTemplate.from_messages([\n    ("system",\n     "اكتب ردود واتساب بيزنس سريعة للرحلة: سعر، تحرك، حجز، مقاعد، متابعة، برنامج. "\n     "كل رد يقفل بسؤال يرجع الكورة للعميل.\\n{format_instructions}"),\n    ("human", "{trip_json}"),\n])\n\nPHOTO_PROMPT = ChatPromptTemplate.from_messages([\n    ("system",\n     "رتّب صور الرحلة للإعلان: أقوى صورة أولا، واستبعد السكرين شوت والصور الضلمة.\\n{format_instructions}"),\n    ("human", "{trip_json}"),\n])\n\n\ndef build_chains(trip: TripIn) -> RunnableParallel:\n    ad_parser = PydanticOutputParser(pydantic_object=AdCopy)\n    replies_parser = PydanticOutputParser(pydantic_object=QuickReplies)\n    photos_parser = PydanticOutputParser(pydantic_object=PhotoOrder)\n\n    ad = (AD_PROMPT.partial(format_instructions=ad_parser.get_format_instructions())\n          | RunnableLambda(lambda _prompt: copy_engine.build_ad(trip).model_dump_json())\n          | ad_parser)\n\n    replies = (REPLIES_PROMPT.partial(format_instructions=replies_parser.get_format_instructions())\n               | RunnableLambda(lambda _prompt: copy_engine.build_replies(trip).model_dump_json())\n               | replies_parser)\n\n    photos = (RunnablePassthrough.assign(\n                  photo_count=RunnableLambda(lambda _x: len(trip.photos)))\n              | PHOTO_PROMPT.partial(format_instructions=photos_parser.get_format_instructions())\n              | RunnableLambda(lambda _prompt: copy_engine.build_photo_order(trip).model_dump_json())\n              | photos_parser)\n\n    return RunnableParallel(ad=ad, replies=replies, photos=photos)\n\n\ndef ad_primary_text_chain(trip: TripIn):\n    """Second, cheaper chain: same ad step but ends in StrOutputParser for the plain caption."""\n    parser = PydanticOutputParser(pydantic_object=AdCopy)\n    return (AD_PROMPT.partial(format_instructions=parser.get_format_instructions())\n            | RunnableLambda(lambda _p: copy_engine.build_ad(trip).model_dump_json())\n            | parser\n            | RunnableLambda(lambda ad: ad.primary_text)\n            | StrOutputParser())\n\n\ndef run_parallel(trip: TripIn) -> dict:\n    return build_chains(trip).invoke({"trip_json": trip.model_dump_json()})\n',
    'pipeline': '"""The pipeline: LangChain chains + Pydantic AI agents + poster, assembled into one Package."""\nfrom __future__ import annotations\n\nimport time\nimport uuid\nfrom datetime import datetime, timezone\nfrom pathlib import Path\n\nfrom . import agents, chains, copy_engine\nfrom .models import Package\nfrom .poster import render_poster\n\nROOT = Path(__file__).resolve().parent.parent\nDATA = ROOT / "data"\n\n\nasync def build_package(trip, base_url: str = "") -> Package:\n    started = time.perf_counter()\n    trace: list[str] = []\n\n    parallel = chains.run_parallel(trip)\n    trace.append("LangChain · RunnableParallel: 3 سلاسل (إعلان + ردود + ترتيب صور) اشتغلوا مع بعض")\n\n    post = await agents.write_post(trip)\n    trace.append("Pydantic AI · post_writer: بوست بمخرَج متحقَّق (السعر والتاريخ في أول سطرين)")\n\n    booking = await agents.write_booking(trip)\n    trace.append("Pydantic AI · booking_writer: رسالة حجز متحقَّق إن فيها المبلغ والرقم")\n\n    poster_spec = copy_engine.build_poster(trip)\n    package_id = uuid.uuid4().hex[:12]\n    hero = next((p.path for p in parallel["photos"].picks if p.path), None)\n    hero_path = None\n    if hero:\n        candidate = Path(hero)\n        hero_path = candidate if candidate.is_absolute() else ROOT / candidate\n    poster_path = DATA / "posters" / f"{package_id}.png"\n    render_poster(poster_spec, poster_path, hero_path)\n    trace.append("Pillow · poster: بوستر 1080x1350 بالعربي متشكّل صح (arabic-reshaper + bidi)")\n\n    pkg = Package(\n        id=package_id,\n        created_at=datetime.now(timezone.utc),\n        trip=trip,\n        post=post,\n        ad=parallel["ad"],\n        quick_replies=parallel["replies"],\n        booking_message=booking,\n        photo_order=parallel["photos"],\n        poster=poster_spec,\n        poster_url=f"{base_url}/poster/{package_id}.png" if base_url else f"/poster/{package_id}.png",\n        tool_trace=trace,\n    )\n    pkg.review = await agents.run_review(pkg)\n    pkg.tool_trace.append(\n        f"Pydantic AI · quality_gate: راجع الباكدج ({pkg.review.score}/100، {len(pkg.review.issues)} ملاحظة)"\n    )\n    pkg.tool_trace.append(f"الوقت الكلي: {time.perf_counter() - started:.2f} ثانية")\n    return pkg\n',
    'reply': '"""Turn a Package into exactly what goes back into the chat: the poster image, then clean copy blocks."""\nfrom __future__ import annotations\n\nfrom pathlib import Path\n\nfrom .models import Package\n\n\ndef format_reply(pkg: Package, poster_path: Path) -> list[dict]:\n    ad = "\\n".join([\n        f"العنوان: {pkg.ad.headline}",\n        f"الوصف: {pkg.ad.description}",\n        f"الزر: {pkg.ad.cta}",\n        "",\n        pkg.ad.primary_text,\n    ])\n    replies = "\\n\\n".join(f"/{r.shortcut}\\n{r.text}" for r in pkg.quick_replies.replies)\n    parts: list[dict] = [{"type": "image", "path": str(poster_path), "caption": ""}]\n    parts.append({"type": "text", "title": "البوست", "body": pkg.post.full_text})\n    parts.append({"type": "text", "title": "نص الإعلان", "body": ad})\n    parts.append({"type": "text", "title": "الردود السريعة", "body": replies})\n    parts.append({"type": "text", "title": "رسالة الحجز", "body": pkg.booking_message.text})\n    if pkg.photo_order.picks:\n        parts.append({"type": "text", "title": "ترتيب الصور", "body": "\\n".join(\n            f"{p.rank}. {p.filename} — {p.reason}" for p in pkg.photo_order.picks)})\n    return parts\n\n\ndef render_preview(parts: list[dict]) -> str:\n    out = []\n    for part in parts:\n        if part["type"] == "image":\n            out.append(f"[صورة] {part[\'path\']}")\n        else:\n            out.append(f"———— {part[\'title\']} ————\\n{part[\'body\']}")\n    return "\\n\\n".join(out)\n',
}

_PKG = "trip_package"
_pkg = types.ModuleType(_PKG)
_pkg.__path__ = []
sys.modules[_PKG] = _pkg

for _name in ['models', 'copy_engine', 'intake', 'poster', 'review', 'agents', 'chains', 'pipeline', 'reply']:
    _mod = types.ModuleType(_PKG + "." + _name)
    _mod.__package__ = _PKG
    _mod.__file__ = str(ROOT / _PKG / (_name + ".py"))
    sys.modules[_PKG + "." + _name] = _mod
    setattr(_pkg, _name, _mod)
    exec(compile(_SOURCES[_name], _mod.__file__, "exec"), _mod.__dict__)

from trip_package import poster, pipeline  # noqa: E402

poster.ASSETS = ROOT                                    # Tajawal-Bold.ttf sits next to server.py
pipeline.DATA = Path(tempfile.mkdtemp(prefix="haidy-"))  # ephemeral, nothing is kept



# ========================= web layer =========================
import base64
import hashlib
import hmac
import io
import time
from datetime import date

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

from trip_package import pipeline
from trip_package.intake import parse_message, to_trip
from trip_package.models import Photo
from trip_package.pipeline import build_package
from trip_package.reply import format_reply

APP_PASSWORD_HASH = os.environ.get("APP_PASSWORD_HASH", "").strip().lower()
COOKIE_NAME = "haidy_pass"
COOKIE_VALUE = hashlib.sha256(("haidy-session:" + APP_PASSWORD_HASH).encode()).hexdigest()
COOKIE_MAX_AGE = 60 * 60 * 24 * 30

app = FastAPI(title="Haidy Travel - trip package", docs_url=None, redoc_url=None)

PAGE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0d3f38">
<title>Haidy Travel — أداة الباكدج</title>
<style>
  :root { --ink:#12232b; --muted:#5d6f78; --line:#dfe7e4; --brand:#0f6b5c; --brand-d:#0b5348; --bg:#f4f7f6; }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  body { margin:0; background:var(--bg); color:var(--ink);
         font-family: "Segoe UI", Tahoma, "Noto Sans Arabic", system-ui, sans-serif;
         font-size:17px; line-height:1.75; }
  header { background: linear-gradient(160deg,#0d3f38,#0f6b5c); color:#fff; padding:18px 16px 16px; }
  header .brand { font-size:20px; font-weight:700; letter-spacing:.4px; }
  header .sub { font-size:14px; opacity:.85; margin-top:2px; }
  main { padding:14px 14px 40px; max-width:620px; margin:0 auto; }
  .card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:16px; margin-bottom:14px; }
  label.lbl { display:block; font-weight:700; font-size:15px; margin-bottom:8px; }
  textarea { width:100%; min-height:150px; padding:12px; border:1px solid var(--line); border-radius:12px;
             font:inherit; font-size:16px; line-height:1.8; resize:vertical; background:#fbfdfc; color:var(--ink); }
  input[type=password] { width:100%; padding:12px; border:1px solid var(--line); border-radius:12px; font:inherit; font-size:16px; }
  input[type=file] { width:100%; font-size:15px; }
  .btn { display:block; width:100%; border:0; border-radius:14px; background:var(--brand); color:#fff;
         font:inherit; font-size:18px; font-weight:700; padding:14px; margin-top:14px; }
  .btn:active { background:var(--brand-d); }
  .btn[disabled] { opacity:.55; }
  .hint { color:var(--muted); font-size:14px; margin-top:8px; }
  .err { color:#a4243b; font-size:15px; margin-top:10px; }
  .poster { width:100%; border-radius:14px; display:block; background:#0b2a3a; }
  .dl { display:block; text-align:center; text-decoration:none; margin-top:10px; padding:12px;
        border:2px solid var(--brand); color:var(--brand); border-radius:14px; font-weight:700; }
  .block { margin-bottom:14px; }
  .block h3 { font-size:16px; margin:0 0 8px; color:var(--brand); }
  .body { background:#fbfdfc; border:1px solid var(--line); border-radius:12px; padding:12px;
          white-space:pre-wrap; word-break:break-word; font-size:16px; line-height:1.85; }
  .copy { margin-top:8px; width:100%; padding:11px; border-radius:12px; border:1px solid var(--line);
          background:#eef4f2; color:var(--brand); font:inherit; font-weight:700; }
  .score { font-size:15px; color:var(--muted); }
  .q { font-size:19px; font-weight:700; }
  .hidden { display:none; }
  .spinner { font-size:15px; color:var(--muted); margin-top:10px; }
</style>
</head>
<body>
<header>
  <div class="brand">HAIDY TRAVEL</div>
  <div class="sub">أداة الباكدج — رحلة واحدة، باكدج كامل</div>
</header>
<main>

  <div class="card" id="loginCard">
    <label class="lbl" for="pw">اكتب كلمة السر</label>
    <input id="pw" type="password" autocomplete="current-password" inputmode="text">
    <button class="btn" id="loginBtn">دخول</button>
    <div class="err hidden" id="loginErr"></div>
  </div>

  <div id="app" class="hidden">
    <div class="card">
      <label class="lbl" for="trip">الصق رسالة الرحلة زي ما هي</label>
      <textarea id="trip" placeholder="مثال: رحلة بورسعيد يوم الأحد 13 ديسمبر، السعر من 299 جنيه للفرد..."></textarea>
      <div class="hint">صورة الرحلة (اختياري) — بتتحط في البوستر.</div>
      <input id="photo" type="file" accept="image/*">
      <button class="btn" id="go">اعمل الباكدج</button>
      <div class="spinner hidden" id="spin">بجهّز الباكدج... ثانية واحدة.</div>
      <div class="err hidden" id="err"></div>
    </div>
    <div id="out"></div>
  </div>

</main>
<script>
const $ = (id) => document.getElementById(id);
let authed = false;

function show(id, on) { $(id).classList.toggle('hidden', !on); }

async function check() {
  const r = await fetch('/api/session', {credentials:'same-origin'});
  const j = await r.json();
  authed = j.authed;
  show('loginCard', !authed);
  show('app', authed);
  if (authed) $('trip').focus();
}

$('loginBtn').onclick = async () => {
  const pw = $('pw').value;
  if (!pw) return;
  const r = await fetch('/api/login', {method:'POST', credentials:'same-origin',
    headers:{'Content-Type':'application/json'}, body: JSON.stringify({password: pw})});
  if (r.ok) { $('pw').value=''; show('loginErr', false); check(); }
  else { $('loginErr').textContent = 'كلمة السر غلط. جرّب تاني.'; show('loginErr', true); }
};
$('pw').addEventListener('keydown', (e) => { if (e.key === 'Enter') $('loginBtn').click(); });

$('go').onclick = async () => {
  const text = $('trip').value.trim();
  if (!text) { $('err').textContent = 'اكتب رسالة الرحلة الأول.'; show('err', true); return; }
  show('err', false); show('spin', true); $('go').disabled = true;
  const fd = new FormData();
  fd.append('text', text);
  const f = $('photo').files[0];
  if (f) fd.append('photo', f);
  try {
    const r = await fetch('/api/package', {method:'POST', credentials:'same-origin', body: fd});
    const j = await r.json();
    if (!r.ok) throw new Error(j.detail || 'حصلت مشكلة');
    render(j);
  } catch (e) {
    $('err').textContent = 'مش قادر أكمّل: ' + e.message;
    show('err', true);
  } finally {
    show('spin', false); $('go').disabled = false;
  }
};

function render(j) {
  const out = $('out');
  out.innerHTML = '';
  if (j.kind === 'questions') {
    const c = document.createElement('div');
    c.className = 'card';
    c.innerHTML = '<div class="q"></div><div class="hint">عدّل رسالة الرحلة بالأرقام دي وابعت تاني.</div>';
    c.querySelector('.q').textContent = j.text;
    out.appendChild(c);
    return;
  }
  const poster = document.createElement('div');
  poster.className = 'card';
  const img = document.createElement('img');
  img.className = 'poster';
  img.src = 'data:image/png;base64,' + j.poster;
  poster.appendChild(img);
  const a = document.createElement('a');
  a.className = 'dl'; a.textContent = 'حمّل البوستر للصور';
  a.href = img.src; a.download = 'haidy-poster.png';
  poster.appendChild(a);
  const h = document.createElement('div');
  h.className = 'hint';
  h.textContent = 'لو التحميل مش بيحفظ: اضغط مطوّل على الصورة واختار «حفظ في الصور».';
  poster.appendChild(h);
  out.appendChild(poster);

  j.blocks.forEach((b) => {
    const c = document.createElement('div');
    c.className = 'card block';
    const t = document.createElement('h3'); t.textContent = b.title;
    const body = document.createElement('div'); body.className = 'body'; body.textContent = b.body;
    const btn = document.createElement('button'); btn.className = 'copy'; btn.textContent = 'انسخ';
    btn.onclick = async () => {
      try { await navigator.clipboard.writeText(b.body); btn.textContent = 'اتنسخ ✓'; }
      catch (e) {
        const r = document.createRange(); r.selectNodeContents(body);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        btn.textContent = 'اضغط مطوّل وانسخ';
      }
      setTimeout(() => { btn.textContent = 'انسخ'; }, 1800);
    };
    c.appendChild(t); c.appendChild(body); c.appendChild(btn);
    out.appendChild(c);
  });

  const foot = document.createElement('div');
  foot.className = 'score';
  foot.textContent = 'مراجعة الجودة: ' + j.score + '/100' + (j.issues && j.issues.length ? ' — ' + j.issues.join(' · ') : '');
  out.appendChild(foot);
  poster.scrollIntoView({behavior:'smooth', block:'start'});
}

check();
</script>
</body>
</html>
"""


def _is_authed(request: Request) -> bool:
    if not APP_PASSWORD_HASH:
        return False
    return hmac.compare_digest(request.cookies.get(COOKIE_NAME, ""), COOKIE_VALUE)


@app.get("/healthz")
def healthz():
    return PlainTextResponse("ok")


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE


@app.get("/api/session")
def session(request: Request):
    return {"authed": _is_authed(request)}


@app.post("/api/login")
async def login(request: Request):
    body = await request.json()
    given = (body or {}).get("password", "") or ""
    hashed = hashlib.sha256(given.encode("utf-8")).hexdigest()
    if not APP_PASSWORD_HASH or not hmac.compare_digest(hashed, APP_PASSWORD_HASH):
        time.sleep(0.4)
        return JSONResponse({"detail": "bad password"}, status_code=401)
    resp = JSONResponse({"ok": True})
    resp.set_cookie(COOKIE_NAME, COOKIE_VALUE, max_age=COOKIE_MAX_AGE,
                    httponly=True, samesite="lax", secure=True)
    return resp


@app.post("/api/package")
async def make_package(request: Request, text: str = Form(...), photo: UploadFile | None = File(None)):
    if not _is_authed(request):
        return JSONResponse({"detail": "unauthorized"}, status_code=401)
    parsed = parse_message(text)
    if parsed.questions:
        qs = parsed.questions
        line = qs[0] if len(qs) == 1 else "محتاج حاجتين بس: " + "، و".join(q.strip("؟") for q in qs[:2]) + "؟"
        return {"kind": "questions", "text": line}

    trip = to_trip(parsed)
    if photo is not None and photo.filename:
        raw = await photo.read()
        if raw:
            try:
                from PIL import Image as _Image
                im = _Image.open(io.BytesIO(raw))
                im = im.convert("RGB")
                im.thumbnail((1600, 1600))
                shot = pipeline.DATA / "uploads" / "hero.jpg"
                shot.parent.mkdir(parents=True, exist_ok=True)
                im.save(shot, "JPEG", quality=88)
                trip.photos = [Photo(filename="hero.jpg", path=str(shot), tags=[])]
            except Exception:
                pass

    pkg = await build_package(trip, base_url="")
    poster_path = pipeline.DATA / "posters" / f"{pkg.id}.png"
    parts = format_reply(pkg, poster_path)
    blocks = [{"title": p["title"], "body": p["body"]} for p in parts if p["type"] == "text"]
    png = base64.b64encode(poster_path.read_bytes()).decode("ascii")
    try:
        poster_path.unlink()
    except OSError:
        pass
    return {
        "kind": "package",
        "id": pkg.id,
        "poster": png,
        "blocks": blocks,
        "score": pkg.review.score,
        "issues": [i.issue for i in pkg.review.issues][:4],
    }
