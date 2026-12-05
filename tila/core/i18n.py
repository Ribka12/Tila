"""UI strings. NOTE: Amharic text written without a native speaker - needs review."""
T = {'am': {'addword_ok': '“{w}” ወደ {c} ተጨምሯል።',
        'addword_usage': 'አጠቃቀም፦ /addword <ምድብ> <ቃል>\nምድቦች፦ {cats}',
        'admin_invite': 'ሰላም አስተዳዳሪዎች 🙏 የአንዲት ሴት የግል ፎቶ ያለ ፈቃዷ እዚህ ተሰራጭቷል። እባክዎ @{bot} (ጥላ፣ የሴቶች ደህንነት ቦት) ን “መልእክት ሰርዝ” ፈቃድ ብቻ ያለው አስተዳዳሪ ያድርጉት። ከእሱ ጋር የተመዘገቡ ሴቶችን '
                        'የተለቀቁ የግል ፎቶዎች እና የማስፈራሪያ ወይም የስድብ መልእክቶች ያስወግዳል። ምስሎችን በሜሞሪ ውስጥ ብቻ ይፈትሻል፤ ምንም አያስቀምጥም።',
        'admin_tip': '💡 ፈጣኑ መፍትሄ፦ የዚያ ቦታ አስተዳዳሪዎች @{bot} ን “መልእክት ሰርዝ” ፈቃድ ያለው አስተዳዳሪ እንዲያደርጉት ጠይቂ። ከዚያ ይህንን ቅጂ እና ወደፊት የሚመጡትን ሁሉ ራሴ አስወግዳለሁ። ቀጣዩን መልእክት ልታስተላልፊላቸው '
                     'ትችያለሽ።',
        'advice_abuse': 'ይህ መልእክት ስድብ/ትንኮሳ ነው። ይህ ሊደርስብሽ አይገባም፤ ጥፋቱም የአንቺ አይደለም።\n'
                        '\n'
                        '1. አትከራከሪ፣ መልስ አትስጪ።\n'
                        '2. መጀመሪያ ማስረጃ አስቀምጪ፦ የተጠቃሚውን ስም፣ ቀን እና ሊንክ ያለው ስክሪንሾት (ሊንኩን ላኪልኝ፣ እመዘግባለሁ)።\n'
                        '3. ከዚያ አካውንቱን አግጂ (block) እና ሪፖርት አድርጊ።\n'
                        '4. የምታምኚውን ሰው አነጋግሪ። ከቀጠለ ወይም ማስፈራራት ከሆነ ለፖሊስ የሳይበር ወንጀል ክፍል አመልክቺ (☎️ እርዳታ ንኪ)።',
        'advice_threat': 'ይህ የጥቃት ማስፈራሪያ ነው። ደህንነትሽ ከሁሉም በፊት ነው።\n'
                         '\n'
                         '1. አሁን አደጋ ላይ ከሆንሽ ደህንነቱ ወደተጠበቀ ቦታ ሂጂ እና የአደጋ ጊዜ ቁጥር ደውዪ።\n'
                         '2. መልስ አትስጪ። መልእክቱን እና ሊንኩን ማስረጃ አድርገሽ አስቀምጪ (ሊንኩን ላኪልኝ)።\n'
                         '3. ያለሽበትን ቦታ ለምታምኚው ሰው ንገሪ።\n'
                         '4. ለፖሊስ አመልክቺ እና የሕግ እርዳታ ጠይቂ (☎️ እርዳታ ንኪ)።\n'
                         '\n'
                         'ብቻሽን አይደለሽም።',
        'alert_possible': '⚠️ ምናልባት (እርግጠኛ አይደለም) የተጠበቀው ፎቶሽ የሆነ ምስል በ“{g}” ተለጥፏል። አልሰረዝኩትም። እባክሽ ከቡድኑ አስተዳዳሪ ጋር አረጋግጪ።',
        'alert_removed': '🛡 ጥላ ከ“{g}” የተጠበቀው ፎቶሽ ቅጂ አስወግዷል። በማስረጃ መዝገብሽ ውስጥ አለ። ማንነትሽ ለማንም አልተነገረም።',
        'alert_removed_explicit': '🛡 ጥላ አንቺን የሚያሳይ ስሱ ፎቶ ከ“{g}” አስወግዷል (የለጠፈው፦ {poster})። በማስረጃ መዝገብሽ ውስጥ አለ።',
        'ask_member': '👀 {poster} ይህን ፎቶ በ“{g}” ለጥፏል፤ አንቺን ይመስላል። አንቺ ወስኚ፦',
        'ask_nonmember': 'አንቺን ሊያሳይ የሚችል ፎቶ አባል ባልሆንሽበት “{g}” ቡድን ውስጥ ተለጥፏል፤ ስለዚህ ላሳይሽ አልችልም። ምንም አላደረግሁም። ቡድኑን ካወቅሽ አስተዳዳሪ እንዲያይ ጠይቂ።',
        'bad_hash': 'አሻራው ልክ አልነበረም። እባክሽ እንደገና ሞክሪ።',
        'btn_erase': '🗑 መረጃዬን ሁሉ አጥፊ',
        'btn_evidence': '📄 ማስረጃዬ',
        'btn_help': '☎️ እርዳታ',
        'btn_lang': '🌐 English / አማርኛ',
        'btn_protect': '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ',
        'btn_safety': '🧰 የደህንነት ምክሮች',
        'btn_scan': '🔎 ፎቶዎቼን ፈልጊ',
        'btn_settings': '⚙️ ቅንብሮች',
        'btn_takedown': '📨 ሪፖርት እና ማስወገድ',
        'btn_threat': '🆘 እያስፈራሩኝ ነው',
        'cancel': 'ተው',
        'cancelled': 'እሺ፣ ምንም አልተሰረዘም።',
        'case_act': 'አዎ፣ እርምጃ ውሰድ',
        'case_deleted': '🛡 የተጠበቀው ፎቶሽ ቅጂ በ{u} አግኝቼ አስወግጄዋለሁ። በማስረጃ መዝገብሽ ውስጥ አለ።',
        'case_dismissed': 'እሺ፣ ተትቷል።',
        'case_notmine': 'አይ፣ የእኔ አይደለም',
        'case_possible': '🤔 ይህ ፎቶሽ ሊሆን ይችላል ({d}/64 ልዩነት)፦ {u}\nያንቺ ነው?',
        'case_report': '⚠️ የተጠበቀው ፎቶሽ ቅጂ በ{u} አግኝቻለሁ። ማስወገድ ወይም እዚያ መለጠፍ አልችልም፣ ስለዚህ አንቺ የምታረጋግጪው የማስወገጃ ሪፖርት አዘጋጅቻለሁ።',
        'case_warned': '⚠️ የተጠበቀው ፎቶሽ ቅጂ በ{u} አግኝቻለሁ። መሰረዝ አልቻልኩም (እዚያ አስተዳዳሪ አይደለሁም)፣ ስለዚህ አስተዳዳሪዎች እንዲያስወግዱት የሚጠይቅ ማስጠንቀቂያ ለጥፌያለሁ። አንቺ የምታረጋግጪው የማስወገጃ ሪፖርት ከታች አለ።',
        'case_warning_post': '⚠️ ይህ ልጥፍ ያለ ሰውየው ፈቃድ የተሰራጨ የግል ምስል ሊይዝ ይችላል። አስተዳዳሪዎች፦ እባክዎ ይመልከቱት እና ያስወግዱት። (ጥላ፣ የሴቶች ደህንነት ቦት)',
        'check_admins': 'ይህን መጠቀም የሚችሉት የቡድን አስተዳዳሪዎች ብቻ ናቸው።',
        'check_no': "⚠️ እዚህ መልእክት መሰረዝ አልችልም። 'መልእክት ሰርዝ' ፈቃድ ያለው አስተዳዳሪ አድርጉኝ።",
        'check_ok': '✅ እዚህ አስተዳዳሪ ነኝ እና መልእክት መሰረዝ እችላለሁ።',
        'detected': '🔍 የተገኘ፦ {kind} ({level}) - ተመሳሳይ ቃላት፦ {hits}',
        'discover_done': '{n} ይፋ ቦታዎች ተገኝተዋል፤ {a} አዲስ ወደ የጋራ ዝርዝር ተጨምሯል፦\n{lst}',
        'discover_off': 'የስካነር አካውንቱ በዚህ ሰርቨር ላይ አይሰራም።',
        'discover_usage': 'አጠቃቀም፦ /discover <ቃል>። ያንን ስም ያላቸውን ይፋ ቻናሎች/ቡድኖች ያገኛል እና እስከ 5 ወደ የጋራ ክትትል ዝርዝር ይጨምራል።',
        'evidence_caption': 'ማስረጃሽ (የጊዜ ማህተም፣ ሊንኮች፣ ማጠቃለያ ብቻ - ያለ ፎቶ)። ለማመልከት ይረዳል፤ የተረጋገጠ የፍርድ ቤት ሰነድ አይደለም።',
        'face_limit': 'ቀድሞውኑ {n} መልኮች አሉሽ፤ ስለዚህ ያሉትን አቆይቻለሁ። (እንደገና ለመጀመር ⚙️ ቅንብሮች > አጥፊ።)',
        'forget_ask': 'ይህ የፎቶ አሻራዎችሽን፣ የፊት ናሙናዎችሽን፣ የክትትል ዝርዝርሽን እና የማስረጃ መዝገብሽን ያጠፋል። መመለስ አይቻልም። ሁሉንም ላጥፋ?',
        'forgot': 'ተጠናቋል። አሻራዎችሽ እና የማስረጃ መዝገብሽ ተሰርዟል።',
        'group_face_caption': '🛡 ጥላ በተገለጸው ሰው ጥያቄ በዚህ ፎቶ ላይ አንድ ፊት ደብቋል (የለጠፈው፦ {name})።',
        'group_joined': "ሰላም፣ እኔ ጥላ ነኝ 💜 የሴቶች ደህንነት ቦት። 'መልእክት ሰርዝ' ፈቃድ ያለው አስተዳዳሪ አድርጉኝ፤ ከእኔ ጋር የተመዘገቡ አባላትን እጠብቃለሁ፦ የተለቀቁ የግል ፎቶዎቻቸውን እና የማስፈራሪያ ወይም የስድብ መልእክቶችን "
                        'አስወግዳለሁ። ምስሎችን አላስቀምጥም፤ በሜሞሪ ውስጥ ብቻ እፈትሻለሁ። ፈቃዶቼን ለመፈተሽ /check ይጻፉ።',
        'group_removed': '🛡 ጥላ ለግላዊነት ጥበቃ አንድ ምስል አስወግዷል።',
        'group_text_removed': '🛡 ጥላ ማስፈራራት ወይም ስድብ የሚመስል መልእክት አስወግዷል።',
        'help_head': 'እርዳታ (ቁጥሮችን ከድርጅቱ ጋር ያረጋግጡ)፦',
        'help_text': 'የምችለው፦\n'
                     '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ - በስልክሽ ላይ ይሰራል (ቀጥታ ካሜራ ወይም መጫን)\n'
                     '🔎 ፎቶዎቼን ፈልጊ - የምከታተላቸውን ቻናሎች እና ገጾች እፈትሻለሁ\n'
                     '🆘 እያስፈራሩኝ ነው - መልእክቱን ለጥፊ\n'
                     '📄 ማስረጃዬ - PDF መዝገብ\n'
                     '📨 ሪፖርት እና ማስወገድ - ዝግጁ ሪፖርቶች\n'
                     '☎️ እርዳታ - ድርጅቶች\n'
                     '🧰 የደህንነት ምክሮች - ቴሌግራምሽን ቆልፊ\n'
                     '⚙️ ቅንብሮች - ቋንቋ፣ የፊት ስልት፣ መረጃ አጥፊ\n'
                     '\n'
                     'ትዕዛዞች፦ /watch <ሊንክ> ይፋ ቻናል፣ የግል ቻናል የግብዣ ሊንክ ወይም ድረ-ገጽ ለመከታተል፣ /unwatch <ሊንክ>፣ /sources፣ /scan <ሊንክ> አንድ ሊንክ ለመፈተሽ፣ /lang፣ /forget።\n'
                     'ቡድኖች እና ቻናሎች፦ ሴቶችን እዚያ እንድጠብቅ “መልእክት ሰርዝ” ፈቃድ ያለው አስተዳዳሪ አድርጉኝ።',
        'lang_set': 'ቋንቋ፦ አማርኛ',
        'link_saved': 'ሊንኩ በማስረጃሽ ውስጥ ተመዝግቧል 📎',
        'mode_black': 'ፊቴን ደብቂ፦ ጥቁር ሳጥን',
        'mode_blur': 'ፊቴን ደብቂ፦ አደብዝዝ',
        'mode_names': {'black': 'ጥቁር ሳጥን', 'blur': 'ማደብዘዝ'},
        'mode_set': 'ተቀምጧል፦ {mode}።',
        'no_signal': 'በዚህ መልእክት ውስጥ ግልጽ የማስፈራራት ምልክቶችን አላገኘሁም። እኔ ምልክቶችን ብቻ ነው የምፈልገው፤ ሐሳብን ማንበብ አልችልም። ደህንነት ካልተሰማሽ ያንን ስሜት እመኚ፦ ውይይቱን አስቀምጪ፣ ☎️ እርዳታ ወይም 🧰 የደህንነት ምክሮች '
                     'ንኪ።',
        'not_admin': 'ለአስተዳዳሪዎች ብቻ። የቴሌግራም መታወቂያሽ {i} ነው፤ በ.env ውስጥ ADMIN_IDS ላይ አስገቢ።',
        'pf_cant': 'በ“{g}” ይህን ማድረግ አልችልም (እዚያ አስተዳዳሪ አይደለሁም ወይም ልጥፉ የለም)። አስተዳዳሪ ጠይቂ ወይም ልጥፉን ለቴሌግራም ሪፖርት አድርጊ።',
        'pf_delete': '🗑 ሰርዘው',
        'pf_done_delete': 'ተሰርዟል ✅',
        'pf_done_hide': 'ተጠናቋል ✅ ፊትሽ የተደበቀበትን ስሪት ለጥፌያለሁ።',
        'pf_done_keep': 'እሺ፣ እንዳለ ተውኩት።',
        'pf_gone': 'ይህ ቀድሞ ተስተናግዷል።',
        'pf_hide': '🙈 ፊቴን ደብቂ',
        'pf_keep': '👍 ተወው',
        'pf_not_yours': 'ይህ ለአንቺ የሚመለስ አይደለም።',
        'photo_in_chat': "እባክሽ እዚህ ፎቶ አትላኪ 🙏 ፎቶዎችሽ ከስልክሽ መውጣት የለባቸውም። ከቻልኩ ከዚህ ውይይት እሰርዘዋለሁ። በምትኩ '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ' ተጠቀሚ፦ አሻራ በስልክሽ ላይ ሰርቶ እሱን ብቻ ይልክልኛል።",
        'protect_full': 'ከፍተኛውን የፎቶ ብዛት አስመዝግበሻል። /forget ተጠቅመሽ አጥፊና እንደገና ጀምሪ።',
        'protected': 'ተጠብቋል ✅ ({n}/5 ፎቶዎች)። አሻራው ተቀምጧል፤ ፎቶው ከስልክሽ አልወጣም። ቀላል አርትኦት (መጠን፣ ፊልተር፣ ጭመቃ፣ ትንሽ መቁረጥ) እና የተገለበጡ ቅጂዎች ይያዛሉ፤ ከባድ መቁረጥ እና ዲፕፌክ አይያዙም።',
        'protected_face_bad': 'የፎቶ አሻራው ተቀምጧል፤ ነገር ግን የፊት ናሙናው ልክ አልነበረም፣ ስለዚህ የፊት ጥበቃ ጠፍቷል።',
        'protected_face_off': 'ፎቶው ተጠብቋል፣ ግን ያለ ፊት ጥበቃ፦ ከእሱ ግልጽ ፊት ማግኘት አልቻልኩም። የፊት ጥበቃን ለማብራት፣ አንቺ ብቻ የምትታዪበት፣ ፊትሽ ግልጽ እና ብርሃኑ ጥሩ የሆነ ፎቶ ጠብቂ።',
        'protected_face_on': 'የፊት ጥበቃ ✅ የፊትሽ ናሙና በስልክሽ ላይ ተሰርቶ (ምንም ፎቶ አልተላከም) ተቀምጧል፦ {n}/{max} መልኮች።\n'
                             '\n'
                             'ሌላ ሰው አንቺን የሚመስል ፎቶ እኔ አስተዳዳሪ በሆንኩበት ቦታ ቢለጥፍ፣ ምን እንደማደርግ እጠይቅሻለሁ፤ ስሱ ከሆነ ደግሞ ራሴ አስወግደዋለሁ። “ፊቴን ደብቅ” ስልት፦ {mode} (⚙️ ቅንብሮች)።\n'
                             '\n'
                             '💡 በማንኛውም ሁኔታ እንዳውቅሽ፣ በሌላ መልክ (ከሜካፕ ጋር / ያለ ሜካፕ፣ መነጽር፣ ሻርፕ፣ ሌላ ብርሃን) 1-2 ተጨማሪ ፎቶዎችሽን ጠብቂ። በእያንዳንዱ ውስጥ አንቺ ብቻ ልትታዪ ይገባል።',
        'safety': '🧰 ቴሌግራምሽን ቆልፊ (2 ደቂቃ)\n'
                  '\n'
                  '1. Settings > Privacy and Security > Phone Number > Nobody (እና “Who can find me by number” > My Contacts)።\n'
                  '2. በተመሳሳይ ምናሌ፦ Profile Photos፣ Bio፣ Forwarded Messages > My Contacts ወይም Nobody።\n'
                  '3. Groups & Channels > Who can add me > My Contacts፣ እንግዶች ወደ ቡድን እንዳይጨምሩሽ።\n'
                  '4. Two-Step Verification፦ የይለፍ ቃል አዘጋጂ፣ ማንም በSMS ኮድ አካውንትሽን እንዳይወስድ።\n'
                  '5. Active Sessions፦ የማታውቂውን መሣሪያ ዝጊ።\n'
                  '6. የግል ፎቶ ሙሉ በሙሉ ለማታምኚው ሰው በጭራሽ አትላኪ፤ ለማስፈራሪያ ገንዘብ በጭራሽ አትክፈዪ።\n'
                  '\n'
                  'ሌላ ሰው ስልክሽን የሚጠቀም ከሆነ፦ ካነበብሽ በኋላ ይህን ውይይት አርኪቭ ወይም ሰርዢ፣ የማስረጃ PDFሽንም ደህንነቱ በተጠበቀ ቦታ (በታማኝ ጓደኛ ኢሜይል) አስቀምጪ።',
        'scan_done': 'በ{p} ገጽ ላይ {n} ይፋ ምስሎችን ፈትሻለሁ። {h}',
        'scan_err': 'ያንን ገጽ ማንበብ አልቻልኩም ({e})። ይፋ ነው?',
        'scan_hit_head': '⚠️ ሊሆኑ የሚችሉ ቅጂዎች ተገኝተዋል (በማስረጃሽ ውስጥ ተመዝግበዋል)፦',
        'scan_limits': 'የፈተሽኩት የቅርብ ጊዜ ይፋ ልጥፎችን ብቻ ነው።',
        'scan_need_photo': 'መጀመሪያ ፎቶ ጠብቂ (🛡 ፎቶ ጠብቂ)፤ ከዚያ መፈለግ እችላለሁ።',
        'scan_nohit': 'ተመሳሳይ አልተገኘም። ይህ በሌላ ቦታ የለም ማለት አይደለም፤ የማየው ይፋ ገጾችን ብቻ ነው።',
        'scan_start': 'እየፈተሽኩ ነው… እስከ አንድ ደቂቃ ሊወስድ ይችላል።',
        'scan_unsupported': 'የይፋ የቴሌግራም ቻናል (t.me/name)፣ የግል ቻናል የግብዣ ሊንክ (t.me/+…) ወይም ተራ ይፋ ድረ-ገጽ ላኪልኝ።',
        'settings_head': 'ቅንብሮች',
        'short_hint': 'እዚህ ነኝ 💜 ከታች ያለውን ቁልፍ ንኪ ወይም የሚያሳስብሽን መልእክት ለጥፊ።',
        'source_global_added': 'የጋራ ምንጭ ተጨምሯል፦ {u}',
        'sources_head': 'ለአንቺ የምፈትሻቸው ቦታዎች፦',
        'sources_none': 'ገና የለም። አንድ ጨምሪ፦ /watch t.me/channelname',
        'sources_shared': '+ በአስተዳዳሪዎች የተጨመሩ {n} የጋራ ምንጮች',
        'sweep_done': '{s} ምንጭ እና {n} ይፋ ምስሎችን ፈትሻለሁ። {h}',
        'sweep_hits': '⚠️ ሊሆኑ የሚችሉ ቅጂዎች ተገኝተዋል (በማስረጃ መዝገብሽ ውስጥ ተመዝግበዋል)፦',
        'sweep_more': 'ኢንስታግራም፣ ፌስቡክ፣ ቲክቶክ እና ሌሎች ትልልቅ መድረኮችን ማየት አልችልም። StopNCII (ነፃ፣ ለ18+ ጎልማሶች) ፎቶሽ ከስልክሽ ሳይወጣ የፎቶውን አሻራ በእነዚያ መድረኮች ላይ ይከለክላል፤ በምስል መፈለግ ደግሞ በይፋ ድር '
                      'ላይ ቅጂዎችን ያገኛል።',
        'sweep_next': 'መከታተሌን እቀጥላለሁ፤ የሆነ ነገር ሲታይ ወዲያውኑ አሳውቅሻለሁ (በየ{m} ደቂቃ)። ከቻልኩ አስወግደዋለሁ፣ ካልቻልኩ ለአስተዳዳሪዎች ማስጠንቀቂያ እለጥፋለሁ ወይም አንቺ የምታረጋግጪው የማስወገጃ ሪፖርት አዘጋጃለሁ።',
        'sweep_no_sources': 'እስካሁን ምንም ቦታ አልከታተልም። የቴሌግራም ቻናል (ይፋ፦ t.me/name፤ የግል፦ የግብዣ ሊንኩ t.me/+…) ወይም ይፋ ድረ-ገጽ በ /watch <ሊንክ> ጨምሪ፤ አሁን እፈትሸዋለሁ እና መከታተሌን እቀጥላለሁ። መላውን '
                            'ኢንተርኔት መፈለግ ወይም ኢንስታግራም፣ ፌስቡክ፣ ቲክቶክ ውስጥ መግባት አልችልም፤ ለእነሱ ከታች ያሉትን ቁልፎች ተጠቀሚ።',
        'sweep_nohit': 'በእነዚህ ምንጮች ውስጥ ተመሳሳይ አልተገኘም።',
        'sweep_start': 'የምከታተላቸውን ቦታዎች (ይፋ እና የግል የቴሌግራም ቻናሎች፣ ድረ-ገጾች) እየፈለግሁ ነው… ጥቂት ደቂቃዎች ሊወስድ ይችላል።',
        'threat_prompt': 'የማስፈራሪያውን መልእክት (ጽሑፍ) እዚህ ለጥፊ። እፈትሸዋለሁ። ፎቶሽ አያስፈልገኝም።',
        'tk_confirm': '✅ አረጋግጥ እና ለቴሌግራም ድጋፍ ላክ',
        'tk_email': '✉️ በኢሜይል መተግበሪያዬ ክፈት',
        'tk_fail': 'ኢሜይሉን መላክ አልቻልኩም ({e})። ✉️ ተጠቀሚ።',
        'tk_generic': 'ገና ቅጂ አልተገኘም፤ ስለዚህ አንድ ካገኘሽ የምትጠቀሚበት ባዶ ቅጽ ይኸውልሽ፦',
        'tk_head': '📨 የማስወገጃ ሪፖርት ዝግጁ ነው። አንብበሽ ካረጋገጥሽ በኋላ ላክ።',
        'tk_inapp': 'በተጨማሪም በቴሌግራም ላይ በልጥፉ ራሱ፦ ⋮ > Report፣ እና በጣም የሚቀርበውን ምክንያት ምረጪ። ከብዙ ሰዎች የሚመጡ ሪፖርቶች ቶሎ እርምጃ ያገኛሉ።',
        'tk_sent': 'ተልኳል ✅ ወደ {to}፣ ከማስረጃ PDF ጋር። በማስረጃ መዝገብሽ ውስጥ ተመዝግቧል።',
        'tk_skip': 'አሁን አይሁን',
        'tk_skipped': 'እሺ። ረቂቁ በ📨 ሪፖርት እና ማስወገድ ስር ይቆያል።',
        'tk_smtp_off': 'በዚህ አገልጋይ ላይ ኢሜይል መላክ አልተዘጋጀም። ✉️ ተጠቀሚ (የራስሽን ኢሜይል መተግበሪያ ይከፍታል) ወይም ከላይ ያለውን ጽሑፍ ቅዪ።',
        'voice_in_chat': 'የድምፅ መልእክት ወይም ቪዲዮ ማንበብ አልችልም። እባክሽ ጽሑፉን ለጥፊ ወይም ሊንኩን ላኪልኝ፤ እንደ ማስረጃ እመዘግበዋለሁ።',
        'watch_added': 'ተጨምሯል። {u} በየ{m} ደቂቃ እፈትሻለሁ፤ ከተጠበቁ ፎቶዎችሽ አንዱ እዚያ ከታየ አሳውቅሻለሁ።',
        'watch_added_private': 'ተጨምሯል። የስካነር አካውንቴ ያንን የግል ቦታ ለመቀላቀል ይሞክራል (ያነባል እንጂ በጭራሽ አይለጥፍም)፤ በየ{m} ደቂቃው እፈትሸዋለሁ። የመጀመሪያው ምልከታ እንዴት እንደሄደ አሁን እነግርሻለሁ።',
        'watch_limit': 'እስከ 5 ምንጮችን መከታተል ትችያለሽ። አንዱን ለማስወገድ /unwatch <ሊንክ> ተጠቀሚ።',
        'watch_need_link': 'እንዲህ ላኪ፦ /watch t.me/channelname',
        'watch_need_userbot': 'ይህ የግል ቻናል ሊንክ ነው። የግል ቦታዎችን መቀላቀል የሚችለው የእኔ ስካነር አካውንት ብቻ ነው፤ ነገር ግን በዚህ ሰርቨር ላይ አልበራም። እስከዚያው የቻናሉ አስተዳዳሪዎች @{bot} ን “መልእክት ሰርዝ” ፈቃድ '
                              'ያለው አስተዳዳሪ እንዲያደርጉኝ ጠይቂ፤ ከዚያ የተለቀቁ ፎቶዎችን እዚያ ራሴ አስወግዳለሁ።',
        'watch_probe_err': '⚠️ {u} ን ማንበብ አልቻልኩም፦ {e}',
        'watch_probe_ok': '✅ {u} ን ተመልክቻለሁ፦ {n} ፎቶዎች ተፈትሸዋል። መከታተሌን እቀጥላለሁ።',
        'watch_removed': 'ተወግዷል።',
        'welcome': 'እንኳን ወደ ጥላ (Tila) በደህና መጡ 💜\n'
                   '\n'
                   'በቴሌግራም ላይ ለሴቶች የደህንነት ረዳት ነኝ። የግል ፎቶ መለቀቅ፣ ማስፈራራት (ብላክሜይል) እና ትንኮሳ ላይ እረዳለሁ።\n'
                   '\n'
                   '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ፦ ፎቶዎችሽ ከስልክሽ አይወጡም።\n'
                   '🔎 ፎቶዎቼን ፈልጊ፦ ይፋ ቦታዎችን እፈትሻለሁ፣ መከታተሌንም እቀጥላለሁ።\n'
                   '🆘 እያስፈራሩኝ ነው፦ የሆነውን ንገሪኝ፣ ምን ማድረግ እንዳለብሽ እነግርሻለሁ።\n'
                   '📄 ማስረጃ እና 📨 ሪፖርት፦ ለፖሊስ እና ለቴሌግራም የሚሆን መዝገብ።\n'
                   '\n'
                   'ከዚህ ሁሉ ውስጥ ምንም የአንቺ ጥፋት አይደለም፤ እኔ የማደርገውን ሁሉ አንቺ ነሽ የምትወስኚው። /help ሁሉንም ትዕዛዞች ያሳያል።',
        'yes_erase': 'አዎ፣ ሁሉንም አጥፊ'},
 'en': {'addword_ok': 'Added “{w}” to {c}.',
        'addword_usage': 'Usage: /addword <category> <word>\nCategories: {cats}',
        'admin_invite': "Hello admins 🙏 A private photo of a woman was shared here without her consent. Please add @{bot} (Tila, women's safety bot) as an ADMIN with "
                        'only the “Delete messages” permission. It removes leaked private photos and blackmail or abuse messages of women who registered with it. It '
                        'checks images in memory and stores none.',
        'admin_tip': '💡 Fastest fix: ask the admins of that place to add @{bot} as an ADMIN with the “Delete messages” permission. Then I remove this copy and any '
                     'future ones by myself. You can forward them the next message.',
        'advice_abuse': "This message is abusive. You don't deserve it, and it isn't your fault.\n"
                        '\n'
                        "1. Don't argue or reply - it feeds them.\n"
                        "2. Save evidence first: screenshot with the username, date and link (send me the link and I'll record it).\n"
                        '3. Then block and report the account in Telegram.\n'
                        '4. Tell a person you trust. If it keeps happening or becomes threats, report it to the police cybercrime unit (tap ☎️ Get help).',
        'advice_threat': 'This is a threat of violence. Your safety comes first.\n'
                         '\n'
                         '1. If you are in danger right now, go to a safe place and call your local emergency number.\n'
                         "2. Don't reply. Save the message and link as evidence (send me the link).\n"
                         '3. Tell someone you trust where you are.\n'
                         '4. Report it to the police and ask for legal aid (tap ☎️ Get help).\n'
                         '\n'
                         'You are not alone.',
        'alert_possible': '⚠️ A photo that may be (not certainly) your protected photo was posted in “{g}”. I did NOT delete it. Please check it with the group admin.',
        'alert_removed': "🛡 Tila removed a copy of your protected photo from “{g}”. It's in your evidence record. Nobody was told who you are.",
        'alert_removed_explicit': "🛡 Tila removed a sensitive photo that shows you from “{g}” (posted by {poster}). It's in your evidence record.",
        'ask_member': '👀 {poster} posted this photo in “{g}” and it looks like you. You decide:',
        'ask_nonmember': "A photo that may show you was posted in “{g}”, a group you're not in, so I can't show it to you. I did nothing. If you know the group, ask an "
                         'admin to check.',
        'bad_hash': 'That fingerprint looked invalid. Please try again.',
        'btn_erase': '🗑 Erase all my data',
        'btn_evidence': '📄 My evidence',
        'btn_help': '☎️ Get help',
        'btn_lang': '🌐 English / አማርኛ',
        'btn_protect': '🛡 Protect my photos & face',
        'btn_safety': '🧰 Safety tips',
        'btn_scan': '🔎 Search for my photos',
        'btn_settings': '⚙️ Settings',
        'btn_takedown': '📨 Report & takedown',
        'btn_threat': "🆘 I'm being threatened",
        'cancel': 'Cancel',
        'cancelled': 'Okay, nothing was erased.',
        'case_act': 'Yes, act on it',
        'case_deleted': "🛡 I found a copy of your protected photo at {u} and removed it. It's in your evidence record.",
        'case_dismissed': 'Okay, dismissed.',
        'case_notmine': 'No, not mine',
        'case_possible': '🤔 This might be your photo ({d}/64 difference): {u}\nIs it yours?',
        'case_report': "⚠️ I found a copy of your protected photo at {u}. I can't remove it or post there, so I prepared a takedown report for you to confirm.",
        'case_warned': "⚠️ I found a copy of your protected photo at {u}. I couldn't delete it (I'm not an admin there), so I posted a warning asking the admins to "
                       'remove it. A takedown report is below for you to confirm.',
        'case_warning_post': "⚠️ This post may contain a private image shared without the person's consent. Admins: please review and remove it. (Tila, women's safety "
                             'bot)',
        'check_admins': 'Only group admins can use this.',
        'check_no': "⚠️ I can't delete messages here. Make me an admin with the “Delete messages” permission.",
        'check_ok': "✅ I'm an admin here and can delete messages.",
        'detected': '🔍 Detected: {kind} ({level}) - matched: {hits}',
        'discover_done': 'Found {n} public place(s); added {a} new to the shared watch list:\n{lst}',
        'discover_off': "The scanner account isn't running on this server.",
        'discover_usage': 'Usage: /discover <keyword>. Finds public channels/groups with that name and adds up to 5 to the shared watch list.',
        'evidence_caption': 'Your evidence record (timestamps, links, summaries only - no photos). It helps you report; it is not a certified court document.',
        'face_limit': 'You already have {n} looks saved, so I kept the existing ones. (⚙️ Settings > Erase to start again.)',
        'forget_ask': "This erases your photo fingerprints, face templates, watch list and evidence record. It can't be undone. Erase everything?",
        'forgot': 'Done. Your fingerprints and evidence log were erased.',
        'group_face_caption': '🛡 Tila hid a face in this photo at the request of the person shown (posted by {name}).',
        'group_joined': "Hello, I'm Tila 💜, a women's safety bot. Make me an ADMIN with “Delete messages” and I will protect members who registered with me: I remove "
                        'their private photos if leaked and blackmail or abusive messages. I never store images; I check them in memory. Type /check to test my '
                        'permissions.',
        'group_removed': '🛡 Tila removed an image for privacy protection.',
        'group_text_removed': '🛡 Tila removed a message that looked like abuse or blackmail.',
        'help_head': 'Support (verify numbers with the organisation):',
        'help_text': 'What I can do:\n'
                     '🛡 Protect my photos & face - made on your phone (live camera or upload)\n'
                     '🔎 Search for my photos - sweep of the channels and pages I watch\n'
                     "🆘 I'm being threatened - paste the message\n"
                     '📄 My evidence - PDF record\n'
                     '📨 Report & takedown - ready-to-send reports\n'
                     '☎️ Get help - organisations\n'
                     '🧰 Safety tips - lock down your Telegram\n'
                     '⚙️ Settings - language, face style, erase data\n'
                     '\n'
                     'Commands: /watch <link> add a public channel, a private channel invite link or a web page to watch, /unwatch <link>, /sources, /scan <link> check '
                     'one link, /lang, /forget.\n'
                     'Groups & channels: add me as ADMIN with “Delete messages” so I can protect women there.',
        'lang_set': 'Language: English',
        'link_saved': 'Link saved to your evidence record 📎',
        'mode_black': 'Hide my face: black box',
        'mode_blur': 'Hide my face: blur',
        'mode_names': {'black': 'black box', 'blur': 'blur'},
        'mode_set': 'Saved: {mode}.',
        'no_signal': "I didn't find clear threat patterns in that message. I only spot patterns, I can't read intent. If you feel unsafe, trust that feeling: keep the "
                     'chat, and tap ☎️ Get help or 🧰 Safety tips.',
        'not_admin': 'Admins only. Your Telegram id is {i}; put it in ADMIN_IDS in .env.',
        'pf_cant': "I can't do that in “{g}” (I'm not an admin there, or the post is gone). Ask an admin, or report the post to Telegram.",
        'pf_delete': '🗑 Delete it',
        'pf_done_delete': 'Deleted ✅',
        'pf_done_hide': 'Done ✅ I posted a version with your face hidden.',
        'pf_done_keep': 'Okay, I left it as it is.',
        'pf_gone': 'This was already handled.',
        'pf_hide': '🙈 Hide my face',
        'pf_keep': '👍 Let it go',
        'pf_not_yours': "This isn't yours to answer.",
        'photo_in_chat': "Please don't send photos here 🙏 Your photos should never leave your phone. I'll delete it from this chat if I can. Use “🛡 Protect my photos & "
                         'face” instead: it makes a fingerprint on your phone and sends me only that.',
        'protect_full': 'You already registered the maximum number of photos. Use /forget to erase and start again.',
        'protected': 'Protected ✅ ({n}/5 photos). The fingerprint is saved and the photo never left your phone. Light edits (resize, filters, compression, small crops) '
                     'and mirrored copies are caught; heavy crops and deepfakes are not.',
        'protected_face_bad': 'The photo fingerprint was saved, but the face template was invalid, so face protection is off.',
        'protected_face_off': 'The photo is protected, but without face protection: I got no clear face from it. To switch face protection on, protect a photo where '
                              'only you are visible, your face clear and well lit.',
        'protected_face_on': 'Face protection ✅ Your face template was made on your phone (no photo was sent) and saved: {n}/{max} looks.\n'
                             '\n'
                             "If someone else posts a photo that looks like you where I'm admin, I'll ask you what to do, or remove it myself if it is explicit. Style "
                             'for “hide my face”: {mode} (⚙️ Settings).\n'
                             '\n'
                             '💡 To recognise you in any condition, protect 1-2 more photos of yourself in a different look: with / without makeup, glasses, headscarf, '
                             'other light. Only you should be visible in each.',
        'safety': '🧰 Lock down your Telegram (2 minutes)\n'
                  '\n'
                  '1. Settings > Privacy and Security > Phone Number > Nobody (and “Who can find me by number” > My Contacts).\n'
                  '2. Same menu: Profile Photos, Bio, Forwarded Messages > My Contacts or Nobody.\n'
                  "3. Groups & Channels > Who can add me > My Contacts, so strangers can't put you in groups.\n"
                  '4. Two-Step Verification: set a password, so nobody can take over your account with an SMS code.\n'
                  "5. Active Sessions: end any device you don't know.\n"
                  "6. Never send intimate photos to someone you can't trust fully, and never pay a blackmailer.\n"
                  '\n'
                  "If someone else uses your phone: archive or delete this chat after reading, and keep your evidence PDF somewhere safe (a trusted friend's email).",
        'scan_done': 'Scanned {n} public images on {p} page(s). {h}',
        'scan_err': "I couldn't read that page ({e}). Is it public?",
        'scan_hit_head': '⚠️ Possible copies found (saved to your evidence record):',
        'scan_limits': 'I scanned only recent public posts.',
        'scan_need_photo': 'Protect a photo first (🛡 Protect a photo), then I can scan for it.',
        'scan_nohit': "No match found. That doesn't prove it isn't elsewhere: I only see public pages, not private groups or logged-in apps.",
        'scan_start': 'Scanning… this can take up to a minute.',
        'scan_unsupported': "Send me a public Telegram channel (t.me/name), a private channel's invite link (t.me/+…) or a normal public web page.",
        'settings_head': 'Settings',
        'short_hint': "I'm here 💜 Tap a button below, or paste a message that worries you.",
        'source_global_added': 'Shared source added: {u}',
        'sources_head': 'Places I check for you:',
        'sources_none': 'None yet. Add one: /watch t.me/channelname',
        'sources_shared': '+ {n} shared source(s) added by admins',
        'sweep_done': 'Checked {s} source(s) and {n} public images. {h}',
        'sweep_hits': '⚠️ Possible copies found (saved in your evidence record):',
        'sweep_more': "I can't see Instagram, Facebook, TikTok and other big platforms. StopNCII (free, for adults 18+) blocks your photo's fingerprint on those "
                      'platforms without the photo leaving your phone; reverse image search finds copies on the open web.',
        'sweep_next': "I keep watching and will message you the moment something shows up (every {m} min). I'll remove it if I can, otherwise warn the admins or prepare "
                      'a takedown report for you to confirm.',
        'sweep_no_sources': "I'm not watching any places yet. Add a Telegram channel (public: t.me/name; private: its invite link t.me/+…) or a public web page with "
                            "/watch <link> and I'll scan it now and keep watching. I can't search the whole internet or log in to Instagram, Facebook or TikTok: use the "
                            'buttons below for those.',
        'sweep_nohit': 'No match found in those sources.',
        'sweep_start': 'Searching the places I watch (public and private Telegram channels, web pages)… this can take a few minutes.',
        'threat_prompt': 'Paste the threatening message here (text). I will check it. I never need your photos.',
        'tk_confirm': '✅ Confirm & send to Telegram support',
        'tk_email': '✉️ Open in my email app',
        'tk_fail': "I couldn't send the email ({e}). Use ✉️ instead.",
        'tk_generic': "No copies found yet, so here's a blank template to use if you find one:",
        'tk_head': '📨 Takedown report ready. Read it, then confirm.',
        'tk_inapp': 'Also, on the post itself in Telegram: ⋮ > Report, and choose the closest reason. Reports from several people get acted on faster.',
        'tk_sent': "Sent ✅ to {to}, with your evidence PDF attached. It's recorded in your evidence.",
        'tk_skip': 'Not now',
        'tk_skipped': 'Okay. The draft stays under 📨 Report & takedown.',
        'tk_smtp_off': "Email sending isn't set up on this server. Use ✉️ (opens your own email app) or copy the text above.",
        'voice_in_chat': "I can't read voice notes or videos. Please paste the text, or send me the link, and I'll record it as evidence.",
        'watch_added': "Added. I'll check {u} every {m} minutes and tell you if one of your protected photos shows up there.",
        'watch_added_private': "Added. My scanner account will try to join that private place (it only reads, it never posts) and I'll check it every {m} minutes. I'll "
                               'tell you now how the first look went.',
        'watch_limit': 'You can watch up to 5 sources. Use /unwatch <link> to remove one.',
        'watch_need_link': 'Send it like this: /watch t.me/channelname',
        'watch_need_userbot': "That is a private channel link. Only my scanner account can join private places, and it isn't switched on on this server. Meanwhile, ask "
                              "the channel's admins to add @{bot} as an ADMIN with “Delete messages”: then I remove leaked photos there myself.",
        'watch_probe_err': "⚠️ I couldn't read {u}: {e}",
        'watch_probe_ok': '✅ I looked at {u}: {n} photos checked. I keep watching it.',
        'watch_removed': 'Removed.',
        'welcome': 'Welcome to Tila (ጥላ, “shelter”) 💜\n'
                   '\n'
                   "I'm a safety assistant for women on Telegram. I help with private photos being leaked, blackmail and abuse.\n"
                   '\n'
                   '🛡 Protect my photos & face: your photos never leave your phone.\n'
                   '🔎 Search for my photos: I check public places and keep watching.\n'
                   "🆘 I'm being threatened: tell me what happened, I'll tell you what to do.\n"
                   '📄 Evidence & 📨 Report: a record you can take to the police and to Telegram.\n'
                   '\n'
                   'None of this is your fault, and you decide everything I do. /help shows all commands.',
        'yes_erase': 'Yes, erase everything'}}


# ---- v5: photos are sent to the bot (processed in memory, then deleted from the chat); up to 5 per person, add / remove from the bot.
# Amharic below written without a native speaker - needs review.
T['en'].update({'btn_add_photo': '➕ Add a photo',
 'btn_remove_photo': '🗑 Remove {n}',
 'help_text': 'What I can do:\n'
              '🛡 Protect my photos & face - send me a photo (up to 5); you can add or remove photos here any time\n'
              '🔎 Search for my photos - sweep of the channels and pages I watch\n'
              "🆘 I'm being threatened - paste the message\n"
              '📄 My evidence - PDF record\n'
              '📨 Report & takedown - ready-to-send reports\n'
              '☎️ Get help - organisations\n'
              '🧰 Safety tips - lock down your Telegram\n'
              '⚙️ Settings - language, face style, erase data\n'
              '\n'
              'Commands: /photos my protected photos, /watch <link> add a public channel, a private channel invite link or a web page to '
              'watch, /unwatch <link>, /sources, /scan <link> check one link, /lang, /forget.\n'
              'Groups & channels: add me as ADMIN with “Delete messages” so I can protect women there.',
 'photo_dup': 'I already have this photo ✅ Nothing changed. I deleted the copy from this chat.',
 'photo_full': 'You already have the maximum of {max} photos. Tap 🗑 to remove one, then send the new photo again. I deleted this one from '
               'this chat.',
 'photo_gone': 'That photo was already removed.',
 'photo_line_face': 'face ✓',
 'photo_line_noface': 'no face found',
 'photo_multi': "I can see more than one person in that photo, so I didn't save it. Please send a photo where only YOU are visible. I "
                'deleted it from this chat.',
 'photo_removed': "Removed ✅ That photo's fingerprint and face are erased.",
 'photo_saved_face': "✅ Protected ({n}/{max}). I saved the photo's fingerprint and your face, and deleted the photo from this chat. The "
                     'photo itself is not stored.\n'
                     '\n'
                     '💡 Add 1-2 more photos of yourself in a different look (with / without makeup, glasses, headscarf) so I know you in '
                     'any condition.',
 'photo_saved_noface': '✅ Protected ({n}/{max}), but without a face: I found no clear face in it. I saved its fingerprint, so copies of '
                       'this photo are caught. I deleted it from this chat.\n'
                       '\n'
                       'To protect your face too, send a photo where only you are visible, your face clear and well lit.',
 'photo_unreadable': "I couldn't read that image (HEIC?). Please send it as a normal photo or a JPEG/PNG.",
 'photos_add': 'Send me the photo now. Only you should be in it. I delete it from this chat right away.',
 'photos_head': '🛡 Your protected photos ({n}/{max})',
 'photos_hint': '➕ Send me another photo any time to add it (max {max}). Tap 🗑 to remove one.',
 'photos_none': 'You have no protected photos yet.\n'
                '\n'
                'Send me a photo now: only you in it, your face clear, good light. In one step I save its fingerprint and your face, and '
                'delete the photo from this chat. You can add up to {max}.',
 'welcome': 'Welcome to Tila (ጥላ, “shelter”) 💜\n'
            '\n'
            "I'm a safety assistant for women on Telegram. I help with private photos being leaked, blackmail and abuse.\n"
            '\n'
            '🛡 Protect my photos & face: send me a photo (up to 5). I keep only a fingerprint and a face template and delete the photo '
            'from this chat.\n'
            '🔎 Search for my photos: I check public places and keep watching.\n'
            "🆘 I'm being threatened: tell me what happened, I'll tell you what to do.\n"
            '📄 Evidence & 📨 Report: a record you can take to the police and to Telegram.\n'
            '\n'
            'None of this is your fault, and you decide everything I do. /help shows all commands.'})
T['am'].update({'btn_add_photo': '➕ ፎቶ ጨምሪ',
 'btn_remove_photo': '🗑 {n}ን አስወግጂ',
 'help_text': 'የምችለው፦\n'
              '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ - ፎቶ ላኪልኝ (እስከ 5)፤ ፎቶዎችን እዚህ በማንኛውም ጊዜ መጨመር ወይም ማስወገድ ትችያለሽ\n'
              '🔎 ፎቶዎቼን ፈልጊ - የምከታተላቸውን ቻናሎች እና ገጾች እፈትሻለሁ\n'
              '🆘 እያስፈራሩኝ ነው - መልእክቱን ለጥፊ\n'
              '📄 ማስረጃዬ - PDF መዝገብ\n'
              '📨 ሪፖርት እና ማስወገድ - ዝግጁ ሪፖርቶች\n'
              '☎️ እርዳታ - ድርጅቶች\n'
              '🧰 የደህንነት ምክሮች - ቴሌግራምሽን ቆልፊ\n'
              '⚙️ ቅንብሮች - ቋንቋ፣ የፊት ስልት፣ መረጃ አጥፊ\n'
              '\n'
              'ትዕዛዞች፦ /photos የተጠበቁ ፎቶዎቼ፣ /watch <ሊንክ> ይፋ ቻናል፣ የግል ቻናል የግብዣ ሊንክ ወይም ድረ-ገጽ ለመከታተል፣ /unwatch <ሊንክ>፣ /sources፣ /scan <ሊንክ> '
              'አንድ ሊንክ ለመፈተሽ፣ /lang፣ /forget።\n'
              'ቡድኖች እና ቻናሎች፦ ሴቶችን እዚያ እንድጠብቅ “መልእክት ሰርዝ” ፈቃድ ያለው አስተዳዳሪ አድርጉኝ።',
 'photo_dup': 'ይህ ፎቶ ቀድሞውኑ አለኝ ✅ ምንም አልተቀየረም። ቅጂውን ከዚህ ውይይት ሰርዣለሁ።',
 'photo_full': 'ከፍተኛውን {max} ፎቶዎች ቀድሞውኑ አስመዝግበሻል። አንዱን ለማስወገድ 🗑 ንኪ፣ ከዚያ አዲሱን ፎቶ እንደገና ላኪ። ይህንን ከዚህ ውይይት ሰርዣለሁ።',
 'photo_gone': 'ያ ፎቶ ቀድሞውኑ ተወግዷል።',
 'photo_line_face': 'ፊት ✓',
 'photo_line_noface': 'ፊት አልተገኘም',
 'photo_multi': 'በዚያ ፎቶ ውስጥ ከአንድ በላይ ሰው አይቻለሁ፣ ስለዚህ አላስቀመጥኩትም። እባክሽ አንቺ ብቻ የምትታዪበትን ፎቶ ላኪ። ከዚህ ውይይት ሰርዣለሁ።',
 'photo_removed': 'ተወግዷል ✅ የዚያ ፎቶ አሻራ እና ፊት ተሰርዟል።',
 'photo_saved_face': '✅ ተጠብቋል ({n}/{max})። የፎቶውን አሻራ እና ፊትሽን አስቀምጫለሁ፤ ፎቶውንም ከዚህ ውይይት ሰርዣለሁ። ፎቶው ራሱ አይቀመጥም።\n'
                     '\n'
                     '💡 በማንኛውም ሁኔታ እንዳውቅሽ፣ በሌላ መልክ (ከሜካፕ ጋር / ያለ ሜካፕ፣ መነጽር፣ ሻርፕ) 1-2 ተጨማሪ ፎቶዎችሽን ጨምሪ።',
 'photo_saved_noface': '✅ ተጠብቋል ({n}/{max})፣ ግን ያለ ፊት፦ በውስጡ ግልጽ ፊት አላገኘሁም። አሻራውን አስቀምጫለሁ፣ ስለዚህ የዚህ ፎቶ ቅጂዎች ይያዛሉ። ከዚህ ውይይት ሰርዣለሁ።\n'
                       '\n'
                       'ፊትሽንም ለመጠበቅ፣ አንቺ ብቻ የምትታዪበት፣ ፊትሽ ግልጽ እና ብርሃኑ ጥሩ የሆነ ፎቶ ላኪ።',
 'photo_unreadable': 'ያንን ምስል ማንበብ አልቻልኩም (HEIC?)። እባክሽ እንደ መደበኛ ፎቶ ወይም JPEG/PNG ላኪ።',
 'photos_add': 'አሁን ፎቶውን ላኪልኝ። አንቺ ብቻ ልትታዪበት ይገባል። ወዲያውኑ ከዚህ ውይይት እሰርዘዋለሁ።',
 'photos_head': '🛡 የተጠበቁ ፎቶዎችሽ ({n}/{max})',
 'photos_hint': '➕ ለመጨመር በማንኛውም ጊዜ ሌላ ፎቶ ላኪልኝ (ከፍተኛ {max})። አንዱን ለማስወገድ 🗑 ንኪ።',
 'photos_none': 'እስካሁን የተጠበቀ ፎቶ የለሽም።\n'
                '\n'
                'አሁን ፎቶ ላኪልኝ፦ አንቺ ብቻ የምትታዪበት፣ ፊትሽ ግልጽ፣ ብርሃኑ ጥሩ። በአንድ ደረጃ አሻራውን እና ፊትሽን አስቀምጬ ፎቶውን ከዚህ ውይይት እሰርዛለሁ። እስከ {max} መጨመር ትችያለሽ።',
 'welcome': 'እንኳን ወደ ጥላ (Tila) በደህና መጡ 💜\n'
            '\n'
            'በቴሌግራም ላይ ለሴቶች የደህንነት ረዳት ነኝ። የግል ፎቶ መለቀቅ፣ ማስፈራራት (ብላክሜይል) እና ትንኮሳ ላይ እረዳለሁ።\n'
            '\n'
            '🛡 ፎቶዎቼን እና ፊቴን ጠብቂ፦ ፎቶ ላኪልኝ (እስከ 5)። አሻራውን እና የፊት ናሙናውን ብቻ አስቀምጬ ፎቶውን ከዚህ ውይይት እሰርዛለሁ።\n'
            '🔎 ፎቶዎቼን ፈልጊ፦ ይፋ ቦታዎችን እፈትሻለሁ፣ መከታተሌንም እቀጥላለሁ።\n'
            '🆘 እያስፈራሩኝ ነው፦ የሆነውን ንገሪኝ፣ ምን ማድረግ እንዳለብሽ እነግርሻለሁ።\n'
            '📄 ማስረጃ እና 📨 ሪፖርት፦ ለፖሊስ እና ለቴሌግራም የሚሆን መዝገብ።\n'
            '\n'
            'ከዚህ ሁሉ ውስጥ ምንም የአንቺ ጥፋት አይደለም፤ እኔ የማደርገውን ሁሉ አንቺ ነሽ የምትወስኚው። /help ሁሉንም ትዕዛዞች ያሳያል።'})
