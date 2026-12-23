"""What the street says: shop boards, tea stall, packets, bus and plate, in each language.

A board is (title, small line, background, lettering, frame). Copy a block, translate it and pass its key as language.
All names are invented or everyday words.
"""

BN = dict(
    signs=[("মায়ের দোয়া স্টোর", "এখানে সকল প্রকার মুদি মালামাল পাওয়া যায়", "b3202a", "fff4d6", ""), ("ভাই ভাই হোটেল", "ভাত মাছ মাংস ডাল", "1f6b45", "fff4d6", "f2c94c"), ("আল-মদিনা টেইলার্স", "", "1d4e89", "ffffff", ""),
         ("নিউ ঢাকা ফার্মেসি", "২৪ ঘণ্টা খোলা", "f4f4ee", "138a4b", "138a4b"), ("জনতা মোবাইল সার্ভিসিং", "ফ্লেক্সিলোড · বিকাশ", "f2b51d", "8c1616", ""), ("বিসমিল্লাহ বিরিয়ানি", "কাচ্চি · তেহারি · বোরহানি", "7c1f1f", "ffd97a", "ffd97a"),
         ("রূপসী জুয়েলার্স", "", "5b1846", "ffe08a", "ffe08a"), ("পদ্মা লাইব্রেরি", "বই খাতা কলম", "0f6f86", "ffffff", ""), ("মিষ্টি মুখ", "দই · রসমালাই · চমচম", "f6ead0", "b02a37", "b02a37"), ("সোনালী হার্ডওয়্যার", "", "33404f", "ffcf4a", ""),
         ("স্টাইল জেন্টস পার্লার", "", "142a5c", "ff6b57", ""), ("ঢাকা বেকারি", "গরম পাউরুটি ও কেক", "c96b1c", "fff4d6", "")],
    stall=("মামার চা", "দুধ চা ৳১০ · রং চা ৳৬"),
    packets="মজা বিস্কুট চানাচুর লবণ চা মুড়ি সাবান মসলা দুধ চিনি টোস্ট ঝালমুড়ি আচার চকলেট নুডুলস কেক তেল সুজি হলুদ মরিচ".split(),
    bus=("সোনার বাংলা পরিবহন", "মিরপুর-গুলিস্তান"), plate="ঢাকা মেট্রো-থ ১১-৭৪২৯",
)
EN = dict(
    signs=[("CORNER STORE", "Everything you forgot to buy", "b3202a", "fff4d6", ""), ("BROTHERS DINER", "Rice, fish and curry", "1f6b45", "fff4d6", "f2c94c"), ("CITY TAILORS", "", "1d4e89", "ffffff", ""),
           ("GOOD HEALTH PHARMACY", "Open 24 hours", "f4f4ee", "138a4b", "138a4b"), ("PHONE REPAIR", "Screens, batteries, top-up", "f2b51d", "8c1616", ""), ("ROYAL BIRYANI", "Hot and fresh", "7c1f1f", "ffd97a", "ffd97a"),
           ("PEARL JEWELLERS", "", "5b1846", "ffe08a", "ffe08a"), ("RIVER BOOKS", "Books, paper, pens", "0f6f86", "ffffff", ""), ("SWEET CORNER", "Cakes and desserts", "f6ead0", "b02a37", "b02a37"), ("GOLDEN HARDWARE", "", "33404f", "ffcf4a", ""),
           ("STYLE BARBERS", "", "142a5c", "ff6b57", ""), ("DAILY BAKERY", "Warm bread and cake", "c96b1c", "fff4d6", "")],
    stall=("UNCLE'S TEA", "Milk tea · Black tea"),
    packets="FUN BISCUIT CHIPS SALT TEA SNACK SOAP SPICE MILK SUGAR TOAST CRUNCH PICKLE CHOCO NOODLE CAKE OIL FLOUR HONEY CHILLI".split(),
    bus=("SUNRISE TRANSPORT", "CENTRAL - HARBOUR"), plate="CITY 11-7429",
)
HI = dict(
    signs=[("शर्मा जनरल स्टोर", "यहाँ सब सामान मिलता है", "b3202a", "fff4d6", ""), ("भाई भाई ढाबा", "दाल चावल रोटी सब्ज़ी", "1f6b45", "fff4d6", "f2c94c"), ("न्यू सिटी टेलर्स", "", "1d4e89", "ffffff", ""),
           ("जनता मेडिकल", "२४ घंटे खुला", "f4f4ee", "138a4b", "138a4b"), ("मोबाइल रिपेयर", "रिचार्ज · स्क्रीन · बैटरी", "f2b51d", "8c1616", ""), ("शाही बिरयानी", "गरमा गरम", "7c1f1f", "ffd97a", "ffd97a"),
           ("रूपसी ज्वेलर्स", "", "5b1846", "ffe08a", "ffe08a"), ("ज्ञान पुस्तक भंडार", "किताब कॉपी पेन", "0f6f86", "ffffff", ""), ("मिठाई घर", "लड्डू · जलेबी · बर्फी", "f6ead0", "b02a37", "b02a37"), ("सोना हार्डवेयर", "", "33404f", "ffcf4a", ""),
           ("स्टाइल हेयर सैलून", "", "142a5c", "ff6b57", ""), ("ताज़ा बेकरी", "गरम ब्रेड और केक", "c96b1c", "fff4d6", "")],
    stall=("मामा की चाय", "दूध चाय · काली चाय"),
    packets="मज़ा बिस्कुट नमकीन नमक चाय मुरमुरा साबुन मसाला दूध चीनी टोस्ट भेल अचार चॉकलेट नूडल्स केक तेल सूजी हल्दी मिर्च".split(),
    bus=("सवेरा परिवहन", "स्टेशन - बाज़ार"), plate="नगर ११-७४२९",
)
LANGUAGES = dict(bn=BN, en=EN, hi=HI)


def get(language):
    """A key above, or your own dict with the same five entries."""
    if isinstance(language, dict):
        return language
    if language not in LANGUAGES:
        raise ValueError(f"no street words for {language!r}; choose {', '.join(LANGUAGES)} or add a block to stickman/words.py")
    return LANGUAGES[language]
