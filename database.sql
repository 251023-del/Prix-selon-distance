-- ══════════════════════════════════════════════════
--  1. Créer la colonne nom_ar
-- ══════════════════════════════════════════════════
ALTER TABLE villes ADD COLUMN nom_ar VARCHAR(100) DEFAULT NULL;

-- ══════════════════════════════════════════════════
--  2. Remplir nom_ar
-- ══════════════════════════════════════════════════
UPDATE villes SET nom_ar = 'تيجيكجة'     WHERE LOWER(nom) = 'tidjikja';
UPDATE villes SET nom_ar = 'تيشيت'       WHERE LOWER(nom) = 'tichit';
UPDATE villes SET nom_ar = 'مودجيريا'    WHERE LOWER(nom) = 'moudjerya';
UPDATE villes SET nom_ar = 'كيهيدي'      WHERE LOWER(nom) = 'kaedi';
UPDATE villes SET nom_ar = 'مبوط'        WHERE LOWER(nom) = "m'bout";
UPDATE villes SET nom_ar = 'مغامة'       WHERE LOWER(nom) = 'maghama';
UPDATE villes SET nom_ar = 'منقول'       WHERE LOWER(nom) = 'monguel';
UPDATE villes SET nom_ar = 'بركيول'      WHERE LOWER(nom) = 'barkewol';
UPDATE villes SET nom_ar = 'كيفة'        WHERE LOWER(nom) = 'kiffa';
UPDATE villes SET nom_ar = 'كيرو'        WHERE LOWER(nom) = 'guerou';
UPDATE villes SET nom_ar = 'كنكوصة'      WHERE LOWER(nom) = 'kankossa';
UPDATE villes SET nom_ar = 'بومديد'      WHERE LOWER(nom) = 'boumdeid';
UPDATE villes SET nom_ar = 'وادان'       WHERE LOWER(nom) = 'ouaadan';
UPDATE villes SET nom_ar = 'شنقيط'       WHERE LOWER(nom) = 'chinguite';
UPDATE villes SET nom_ar = 'أوجفت'       WHERE LOWER(nom) = 'oujeft';
UPDATE villes SET nom_ar = 'أطار'        WHERE LOWER(nom) = 'atar';
UPDATE villes SET nom_ar = 'ولد ينجي'    WHERE LOWER(nom) = 'ould yenje';
UPDATE villes SET nom_ar = 'سيليبابي'    WHERE LOWER(nom) = 'seylibabi';
UPDATE villes SET nom_ar = 'مذرذرة'      WHERE LOWER(nom) = 'mederdra';
UPDATE villes SET nom_ar = 'روصو'        WHERE LOWER(nom) = 'rosso';
UPDATE villes SET nom_ar = 'ركيز'        WHERE LOWER(nom) = 'rkiz';
UPDATE villes SET nom_ar = 'كور ماسين'   WHERE LOWER(nom) = 'keur mecein';
UPDATE villes SET nom_ar = 'بوتلميت'     WHERE LOWER(nom) = 'boutilimit';
UPDATE villes SET nom_ar = 'واد ناقة'    WHERE LOWER(nom) = 'ouad naga';
UPDATE villes SET nom_ar = 'ألاك'        WHERE LOWER(nom) = 'aleg';
UPDATE villes SET nom_ar = 'مقطع لحجار'  WHERE LOWER(nom) = 'magta-lahjar';
UPDATE villes SET nom_ar = 'مبانة'       WHERE LOWER(nom) = "m'bagne";
UPDATE villes SET nom_ar = 'بوكي'        WHERE LOWER(nom) = 'boghe';
UPDATE villes SET nom_ar = 'بابابي'      WHERE LOWER(nom) = 'bababe';
UPDATE villes SET nom_ar = 'ازويرات'     WHERE LOWER(nom) = 'zouerat';
UPDATE villes SET nom_ar = 'افديريك'     WHERE LOWER(nom) = "f'derick";
UPDATE villes SET nom_ar = 'بير أم قرين' WHERE LOWER(nom) = 'birmoguren';
UPDATE villes SET nom_ar = 'أكجوجت'      WHERE LOWER(nom) = 'akjoujt';
UPDATE villes SET nom_ar = 'بنشاب'       WHERE LOWER(nom) = 'bennchab';
UPDATE villes SET nom_ar = 'النعمة'      WHERE LOWER(nom) = 'nema';
UPDATE villes SET nom_ar = 'عمورج'       WHERE LOWER(nom) = 'amourrj';
UPDATE villes SET nom_ar = 'جكيني'       WHERE LOWER(nom) = 'djigueni';
UPDATE villes SET nom_ar = 'باسكنو'      WHERE LOWER(nom) = 'bassiknou';
UPDATE villes SET nom_ar = 'ضهر أدرار'   WHERE LOWER(nom) = 'dhar adrar';
UPDATE villes SET nom_ar = 'ولاتة'       WHERE LOWER(nom) = 'oualata';
UPDATE villes SET nom_ar = 'تمبدغة'      WHERE LOWER(nom) = 'timbedra';
UPDATE villes SET nom_ar = 'الشامي'      WHERE LOWER(nom) = 'chami';
UPDATE villes SET nom_ar = 'نواذيبو'     WHERE LOWER(nom) = 'nouadhibou';
UPDATE villes SET nom_ar = 'الطينطان'    WHERE LOWER(nom) = 'tintane';
UPDATE villes SET nom_ar = 'كوبني'       WHERE LOWER(nom) = 'kobenni';
UPDATE villes SET nom_ar = 'العيون'      WHERE LOWER(nom) = 'aioun';
UPDATE villes SET nom_ar = 'تمشكط'       WHERE LOWER(nom) = 'tamchekett';
UPDATE villes SET nom_ar = 'نواكشوط'     WHERE LOWER(nom) = 'nouakchott';
UPDATE villes SET nom_ar = 'نبيكة لحواش' WHERE LOWER(nom) = 'nbeiket lahwaach';
UPDATE villes SET nom_ar = 'عدل بقرو'    WHERE LOWER(nom) = 'adel begrou';
UPDATE villes SET nom_ar = 'توييل'       WHERE LOWER(nom) = 'touil';
UPDATE villes SET nom_ar = 'لكصيبة'      WHERE LOWER(nom) = 'lekseiba';
UPDATE villes SET nom_ar = 'مال'         WHERE LOWER(nom) = 'mal';
UPDATE villes SET nom_ar = 'تيكانة'      WHERE LOWER(nom) = 'tekane';
UPDATE villes SET nom_ar = 'غابو'        WHERE LOWER(nom) = 'ghabou';
UPDATE villes SET nom_ar = 'وومبو'       WHERE LOWER(nom) = 'woumpou';