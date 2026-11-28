import os
import json
import asyncio
import edge_tts

NEW_SENTENCES = [
    # ==========================================
    # UNIT: 行程日期與時間 (Date & Time Foundation)
    # ==========================================
    {
        "id": "date_01",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：旅行天數 ＋ 到著時間確認",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "すみません、今回の旅行の日程を確認したいのですが、1月28日の木曜日から2月8日の月曜日までの、11泊12日になりますよね。",
        "tts_text": "すみません、今回の旅行の日程を確認したいのですが、1月28日の木曜日から2月8日の月曜日までの、11泊12日になりますよね。",
        "japanese_ruby": "すみません、<ruby>今回<rt>こんかい</rt></ruby>の<ruby>旅行<rt>りょこう</rt></ruby>の<ruby>日程<rt>にってい</rt></ruby>を<ruby>確認<rt>かくにん</rt></ruby>したいのですが、1<ruby>月<rt>がつ</rt></ruby>28<ruby>日<rt>にち</rt></ruby>の<ruby>木曜日<rt>もくようび</rt></ruby>から2<ruby>月<rt>がつ</rt></ruby>8<ruby>日<rt>ようか</rt></ruby>の<ruby>月曜日<rt>げつようび</rt></ruby>までの、11<ruby>泊<rt>ぱく</rt></ruby>12<ruby>日<rt>にち</rt></ruby>になりますよね。",
        "romaji": "Sumimasen, konkai no ryokou no nittei o kakunin shitai no desu ga, ichigatsu nijyuuhachinichi no mokuyoubi kara nigatsu youka no getsuyoubi made no, jyuuippaku jyuuninichi ni narimasu yo ne.",
        "chinese": "不好意思，我想確認一下這次旅行的日程，是從 1 月 28 日星期四到 2 月 8 日星期一，總共 11 晚 12 天對吧？"
    },
    {
        "id": "date_02",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：旅行天數 ＋ 到著時間確認",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "japanese_raw": "はい、その通りでございます。1月28日の夜20時50分に中部国際空港へご到着ですね。",
        "tts_text": "はい、その通りでございます。1月28日の夜20時50分に中部国際空港へご到着ですね。",
        "japanese_ruby": "はい、その<ruby>通<rt>とお</rt></ruby>りでございます。1<ruby>月<rt>がつ</rt></ruby>28<ruby>日<rt>にち</rt></ruby>の<ruby>夜<rt>よる</rt></ruby>20<ruby>時<rt>じ</rt></ruby>50<ruby>分<rt>ぷん</rt></ruby>に<ruby>中部国際空港<rt>ちゅうぶこくさいくうこう</rt></ruby>へご<ruby>到着<rt>とうちゃく</rt></ruby>ですね。",
        "romaji": "Hai, sono toori de gozaimasu. Ichigatsu nijyuuhachinichi no yoru nijyuuji gojuppun ni Chuubu Kokusai Kuukou e gotouchaku desu ne.",
        "chinese": "是的，沒錯。是 1 月 28 日晚上 20 點 50 分抵達中部國際機場呢。"
    },
    {
        "id": "date_03",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：特殊日期讀音 (1日・2日・3日)",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "青森への移動日は2月2日の火曜日で、その前日の2月1日の月曜日は鈴鹿サーキットですね。2月1日と2日、3日の読み方は何でしたっけ？",
        "tts_text": "青森への移動日は2月2日の火曜日で、その前日の2月1日の月曜日は鈴鹿サーキットですね。2月1日と2日、3日の読み方は何でしたっけ？",
        "japanese_ruby": "<ruby>青森<rt>あおもり</rt></ruby>への<ruby>移動日<rt>いどうび</rt></ruby>は2<ruby>月<rt>がつ</rt></ruby>2<ruby>日<rt>ふつか</rt></ruby>の<ruby>火曜日<rt>かようび</rt></ruby>で、その<ruby>前日<rt>ぜんじつ</rt></ruby>の2<ruby>月<rt>がつ</rt></ruby>1<ruby>日<rt>ついたち</rt></ruby>の<ruby>月曜日<rt>げつようび</rt></ruby>は<ruby>鈴鹿<rt>すずか</rt></ruby>サーキットですね。2<ruby>月<rt>がつ</rt></ruby>1<ruby>日<rt>ついたち</rt></ruby>と2<ruby>日<rt>ふつか</rt></ruby>、3<ruby>日<rt>みっか</rt></ruby>の<ruby>読<rt>よ</rt></ruby>み<ruby>方<rt>かた</rt></ruby>は<ruby>何<rt>なん</rt></ruby>でしたっけ？",
        "romaji": "Aomori e no idoubi wa nigatsu futsuka no kayoubi de, sono zenjitsu no nigatsu tsuitachi no getsuyoubi wa Suzuka Saakitto desu ne. Nigatsu tsuitachi to futsuka, mikka no yomikata wa nan deshita kke?",
        "chinese": "前往青森的移動日是 2 月 2 日星期二，而前一天的 2 月 1 日星期一去鈴鹿賽道對吧。2月1日、2日、3日的日文讀音是什麼來著？"
    },
    {
        "id": "date_04",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：特殊日期讀音 (1日・2日・3日)",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "japanese_raw": "はい、1日は「ついたち」、2日は「ふつか」、3日は「みっか」と読みますよ。4日は「よっか」、5日は「いつか」ですね。",
        "tts_text": "はい、1日は「ついたち」、2日は「ふつか」、3日は「みっか」と読みますよ。4日は「よっか」、5日は「いつか」ですね。",
        "japanese_ruby": "はい、1<ruby>日<rt>ついたち</rt></ruby>は「ついたち」、2<ruby>日<rt>ふつか</rt></ruby>は「ふつか」、3<ruby>日<rt>みっか</rt></ruby>は「みっか」と<ruby>読<rt>よ</rt></ruby>みますよ。4<ruby>日<rt>よっか</rt></ruby>は「よっか」、5<ruby>日<rt>いつか</rt></ruby>は「いつか」ですね。",
        "romaji": "Hai, tsuitachi wa 'tsuitachi', futsuka wa 'futsuka', mikka wa 'mikka' to yomimasu yo. Yokka wa 'yokka', itsuka wa 'itsuka' desu ne.",
        "chinese": "是的，1日讀作「ついたち」、2日讀作「ふつか」、3日讀作「みっか」喔。4日是「よっか」、5日則是「いつか」呢。"
    },
    {
        "id": "date_05",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：營業時間與集合時刻",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "レゴランドと鈴鹿サーキットの営業時間は何時から何時まででしょうか。あと奥入瀬の雪靴ツアーは9時半集合でしたよね。",
        "tts_text": "レゴランドと鈴鹿サーキットの営業時間は何時から何時まででしょうか。あと奥入瀬の雪靴ツアーは9時半集合でしたよね。",
        "japanese_ruby": "レゴランドと<ruby>鈴鹿<rt>すずか</rt></ruby>サーキットの<ruby>営業時間<rt>えいぎょうじかん</rt></ruby>は<ruby>何時<rt>なんじ</rt></ruby>から<ruby>何時<rt>なんじ</rt></ruby>まででしょうか。あと<ruby>奥入瀬<rt>おいらせ</rt></ruby>の<ruby>雪靴<rt>ゆきぐつ</rt></ruby>ツアーは9<ruby>時半<rt>じはん</rt></ruby><ruby>集合<rt>しゅうごう</rt></ruby>でしたよね。",
        "romaji": "Regorando to Suzuka Saakitto no eigyou jikan wa nanji kara nanji made deshou ka. Ato Oirase no yukigutsu tsuaa wa kujihan shuugou deshita yo ne.",
        "chinese": "樂高樂園和鈴鹿賽道的營業時間是幾點到幾點呢？還有奧入瀨的雪鞋健行是 9 點半集合對吧？"
    },
    {
        "id": "date_06",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "scenario": "行程日期與時間：營業時間與集合時刻",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "japanese_raw": "レゴランドは10時から16時まで、鈴鹿は17時までです。奥入瀬ツアーは午前9時半と午後13時の15分前にお越しください。",
        "tts_text": "レゴランドは10時から16時まで、鈴鹿は17時までです。奥入瀬ツアーは午前9時半と午後13時の15分前にお越しください。",
        "japanese_ruby": "レゴランドは10<ruby>時<rt>じ</rt></ruby>から16<ruby>時<rt>じ</rt></ruby>まで、<ruby>鈴鹿<rt>すずか</rt></ruby>は17<ruby>時<rt>じ</rt></ruby>までです。<ruby>奥入瀬<rt>おいらせ</rt></ruby>ツアーは<ruby>午前<rt>ごぜん</rt></ruby>9<ruby>時半<rt>じはん</rt></ruby>と<ruby>午後<rt>ごご</rt></ruby>13<ruby>時<rt>じ</rt></ruby>の15<ruby>分前<rt>ふんまえ</rt></ruby>にお<ruby>越<rt>こ</rt></ruby>しください。",
        "romaji": "Regorando wa juuji kara juurokuji made, Suzuka wa juunanaji made desu. Oirase tsuaa wa gozen kujihan to gogo juusanji no juugofunmae ni okoshi kudasai.",
        "chinese": "樂高樂園是 10 點到 16 點，鈴鹿賽道是到 17 點。奧入瀨導覽請在上午 9 點半與下午 1 點的 15 分鐘前抵達喔。"
    },

    # ==========================================
    # UNIT: 樂高樂園 (LEGOLAND Japan)
    # ==========================================
    {
        "id": "lego_01",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "恐れ入りますが、このアトラクションの身長制限について伺いたいのですが、下の子がまだ95センチくらいでして、大人が同伴すれば乗ることは可能でしょうか。",
        "tts_text": "恐れ入りますが、このアトラクションの身長制限について伺いたいのですが、下の子がまだ95センチくらいでして、大人が同伴すれば乗ることは可能でしょうか。",
        "japanese_ruby": "<ruby>恐<rt>おそ</rt></ruby>れ<ruby>入<rt>い</rt></ruby>りますが、このアトラクションの<ruby>身長制限<rt>しんちょうせいげん</rt></ruby>について<ruby>伺<rt>うかが</rt></ruby>いたいのですが、<ruby>下<rt>した</rt></ruby>の<ruby>子<rt>こ</rt></ruby>がまだ95センチくらいでして、<ruby>大人<rt>おとな</rt></ruby>が<ruby>同伴<rt>どうはん</rt></ruby>すれば<ruby>乗<rt>の</rt></ruby>ることは<ruby>可能<rt>かのう</rt></ruby>でしょうか。",
        "romaji": "Osoreirimasu ga, kono atorakushon no shinchou seigen ni tsuite ukagaitai no desu ga, shita no ko ga mada kyuujuugo-senchi kurai deshite, otona ga douhan sureba noru koto wa kanou deshou ka.",
        "chinese": "不好意思，想請教一下這項設施的身高限制，我家小的孩子大概只有95公分左右，有大人陪同的話可以搭乘嗎？"
    },
    {
        "id": "lego_02",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、身長90センチ以上120センチ未満のお子様は、16歳以上の付き添いの方と同乗していただければご利用いただけますよ。入口のこちらで一度、身長を測らせていただけますか。",
        "tts_text": "はい、身長90センチ以上120センチ未満のお子様は、16歳以上の付き添いの方と同乗していただければご利用いただけますよ。入口のこちらで一度、身長を測らせていただけますか。",
        "japanese_ruby": "はい、<ruby>身長<rt>しんちょう</rt></ruby>90センチ<ruby>以上<rt>いじょう</rt></ruby>120センチ<ruby>未満<rt>みまん</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>は、16<ruby>歳以上<rt>さいいじょう</rt></ruby>の<ruby>付<rt>つ</rt></ruby>き<ruby>添<rt>そ</rt></ruby>いのかたと<ruby>同乗<rt>どうじょう</rt></ruby>していただければご<ruby>利用<rt>りよう</rt></ruby>いただけますよ。<ruby>入口<rt>いりぐち</rt></ruby>のこちらで<ruby>一度<rt>いちど</rt></ruby>、<ruby>身長<rt>しんちょう</rt></ruby>を<ruby>測<rt>はか</rt></ruby>らせていただけますか。",
        "romaji": "Hai, shinchou kyuujuusenchi ijou hyakunijuusenchi miman no okosama wa, juurokusai ijou no tsukisoi no kata to doujou shite itadakereba goriyou itadakemasu yo. Iriguchi no kochira de ichido, shinchou o hakarasete itadakemasu ka.",
        "chinese": "好的，90公分以上未滿120公分的小朋友，只要有16歲以上的陪同者一起搭乘就可以使用喔。方便先在入口這邊幫小朋友量一下身高嗎？"
    },
    {
        "id": "lego_03",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "ありがとうございます。無事にクリアできましたね。あと、大人が3人で子供が2人いるのですが、1台のライドに大人1人と子供2人で一緒に乗ることはできますか。",
        "tts_text": "ありがとうございます。無事にクリアできましたね。あと、大人が3人で子供が2人いるのですが、1台のライドに大人1人と子供2人で一緒に乗ることはできますか。",
        "japanese_ruby": "ありがとうございます。<ruby>無事<rt>ぶじ</rt></ruby>にクリアできましたね。あと、<ruby>大人<rt>おとな</rt></ruby>が3<ruby>人<rt>にん</rt></ruby>で<ruby>子供<rt>こども</rt></ruby>が2<ruby>人<rt>にん</rt></ruby>いるのですが、1<ruby>台<rt>だい</rt></ruby>のライドに<ruby>大人<rt>おとな</rt></ruby>1<ruby>人<rt>にん</rt></ruby>と<ruby>子供<rt>こども</rt></ruby>2<ruby>人<rt>にん</rt></ruby>で<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>乗<rt>の</rt></ruby>ることはできますか。",
        "romaji": "Arigatou gozaimasu. Buji ni kuria dekimashita ne. Ato, otona ga sannin de kodomo ga futari iru no desu ga, ichidai no raido ni otona hitori to kodomo futari de issho ni noru koto wa dekimasu ka.",
        "chinese": "太好了，順利過關了呢。另外，我們有3個大人和2個小孩，一台遊樂設施車廂可以1個大人帶著2個小孩一起坐嗎？"
    },
    {
        "id": "lego_04",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "安全バーの構造上、1つの列には大人1名様につきお子様1名様までのご案内となっております。恐れ入りますが、大人お二人にお子様お一人ずつ付き添っていただく形になります。",
        "tts_text": "安全バーの構造上、1つの列には大人1名様につきお子様1名様までのご案内となっております。恐れ入りますが、大人お二人にお子様お一人ずつ付き添っていただく形になります。",
        "japanese_ruby": "<ruby>安全<rt>あんぜん</rt></ruby>バーの<ruby>構造上<rt>こうぞうじょう</rt></ruby>、1つの<ruby>列<rt>れつ</rt></ruby>には<ruby>大人<rt>おとな</rt></ruby>1<ruby>名様<rt>めいさま</rt></ruby>につきお<ruby>子様<rt>こさま</rt></ruby>1<ruby>名様<rt>めいさま</rt></ruby>までのご<ruby>案内<rt>あんない</rt></ruby>となっております。<ruby>恐<rt>おそ</rt></ruby>れ<ruby>入<rt>い</rt></ruby>りますが、<ruby>大人<rt>おとな</rt></ruby>お<ruby>二人<rt>ふたり</rt></ruby>にお<ruby>子様<rt>こさま</rt></ruby>お<ruby>一人<rt>ひとり</rt></ruby>ずつ<ruby>付<rt>つ</rt></ruby>き<ruby>添<rt>そ</rt></ruby>っていただく<ruby>形<rt>かたち</rt></ruby>になります。",
        "romaji": "Anzenbaa no kouzoujou, hitotsu no retsu ni wa otona ichimeisama ni tsuki okosama ichimeisama made no goannai to natte orimasu. Osoreirimasu ga, otona ofutari ni okosama ohitorizutsu tsukisotte itadaku katachi ni narimasu.",
        "chinese": "由於安全桿的結構限制，一排只能由一位大人陪同一位小朋友搭乘。不好意思，麻煩需要兩位大人分別各陪同一位小朋友乘坐喔。"
    },
    {
        "id": "lego_05",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "なるほど、分かりました。では大人が交代しながら、2組に分かれて乗るようにしますね。",
        "tts_text": "なるほど、分かりました。では大人が交代しながら、2組に分かれて乗るようにしますね。",
        "japanese_ruby": "なるほど、<ruby>分<rt>わ</rt></ruby>かりました。では<ruby>大人<rt>おとな</rt></ruby>が<ruby>交代<rt>こうたい</rt></ruby>しながら、2<ruby>組<rt>くみ</rt></ruby>に<ruby>分<rt>わ</rt></ruby>かれて<ruby>乗<rt>の</rt></ruby>るようにしますね。",
        "romaji": "Naruhodo, wakarimashita. Dewa otona ga koutai shinagara, futakumi ni wakarete noru you ni shimasu ne.",
        "chinese": "原來如此，我明白了。那我們大人輪流，分成兩組搭乘。"
    },
    {
        "id": "lego_06",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "scenario": "樂高樂園：設施身高限制與陪同乘坐規則",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "ご協力ありがとうございます。もしお一人でお待ちになる大人の方がいらっしゃいましたら、「付き添い交代（チャイルドスワップ）」のシステムもご利用いただけますので、お気軽にお声がけくださいね。",
        "tts_text": "ご協力ありがとうございます。もしお一人でお待ちになる大人の方がいらっしゃいましたら、「付き添い交代（チャイルドスワップ）」のシステムもご利用いただけますので、お気軽にお声がけくださいね。",
        "japanese_ruby": "ご<ruby>協力<rt>きょうりょく</rt></ruby>ありがとうございます。もしお<ruby>一人<rt>ひとり</rt></ruby>でお<ruby>待<rt>ま</rt></ruby>ちになる<ruby>大人<rt>おとな</rt></ruby>のかたがいらっしゃいましたら、「<ruby>付<rt>つ</rt></ruby>き<ruby>添<rt>そ</rt></ruby>い<ruby>交代<rt>こうたい</rt></ruby>（チャイルドスワップ）」のシステムもご<ruby>利用<rt>りよう</rt></ruby>いただけますので、お<ruby>気軽<rt>きがる</rt></ruby>にお<ruby>声<rt>こえ</rt></ruby>がけくださいね。",
        "romaji": "Gokyouryoku arigatou gozaimasu. Moshi ohitori de omachi ni naru otona no kata ga irasshaimashitara, 'tsukisoi koutai (chairudo suwappu)' no shisutemu mo goriyou itadakemasu node, okigaru ni okoegake kudasai ne.",
        "chinese": "非常感謝您的配合。如果有需要獨自等待的大人，也可以利用「陪同輪替乘車（Child Swap）」機制，隨時可以向我們反應喔。"
    },

    # ==========================================
    # UNIT: 名古屋科學館 (Nagoya Science Museum)
    # ==========================================
    {
        "id": "sci_01",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "すみません、大人3名と子供2名なのですが、今日のプラネタリウムのチケットを購入したいです。できれば子供たちが見やすいように、5人並びの席を取ることはできますか。",
        "tts_text": "すみません、大人3名と子供2名なのですが、今日のプラネタリウムのチケットを購入したいです。できれば子供たちが見やすいように、5人並びの席を取ることはできますか。",
        "japanese_ruby": "すみません、<ruby>大人<rt>おとな</rt></ruby>3<ruby>名<rt>めい</rt></ruby>と<ruby>子供<rt>こども</rt></ruby>2<ruby>名<rt>めい</rt></ruby>なのですが、<ruby>今日<rt>きょう</rt></ruby>のプラネタリウムのチケットを<ruby>購入<rt>こうにゅう</rt></ruby>したいです。できれば<ruby>子供<rt>こども</rt></ruby>たちが<ruby>見<rt>み</rt></ruby>やすいように、5<ruby>人<rt>にん</rt></ruby><ruby>並<rt>なら</rt></ruby>びの<ruby>席<rt>せき</rt></ruby>を<ruby>取<rt>と</rt></ruby>ることはできますか。",
        "romaji": "Sumimasen, otona sanmei to kodomo nimei nano desu ga, kyou no puranetariumu no chiketto o kounyuu shitai desu. Dekireba kodomotachi ga miyasui you ni, gonin narabi no seki o toru koto wa dekimasu ka.",
        "chinese": "不好意思，我們有3位大人和2位小孩，想要購買今天的天象館門票。為了讓小朋友好觀賞，方便幫我們劃5個相鄰的連號座位嗎？"
    },
    {
        "id": "sci_02",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、本日ですと11時20分の回にまだ空きがございます。中央より少し後方の列でしたら、5名様ご一緒にお並びいただけますが、いかがでしょうか。",
        "tts_text": "はい、本日ですと11時20分の回にまだ空きがございます。中央より少し後方の列でしたら、5名様ご一緒にお並びいただけますが、いかがでしょうか。",
        "japanese_ruby": "はい、<ruby>本日<rt>ほんじつ</rt></ruby>ですと11<ruby>時<rt>じ</rt></ruby>20<ruby>分<rt>ぷん</rt></ruby>の<ruby>回<rt>かい</rt></ruby>にまだ<ruby>空<rt>あ</rt></ruby>きがございます。<ruby>中央<rt>ちゅうおう</rt></ruby>より<ruby>少<rt>すこ</rt></ruby>し<ruby>後方<rt>こうほう</rt></ruby>の<ruby>列<rt>れつ</rt></ruby>でしたら、5<ruby>名様<rt>めいさま</rt></ruby>ご<ruby>一緒<rt>いっしょ</rt></ruby>にお<ruby>並<rt>なら</rt></ruby>びいただけますが、いかがでしょうか。",
        "romaji": "Hai, honjitsu desu to juuichiji nijuppun no kai ni mada aki ga gozaimasu. Chuuou yori sukoshi kouhou no retsu deshitara, gomeisama goissho ni onarabi itadakemasu ga, ikaga deshou ka.",
        "chinese": "好的，今天的話11點20分的場次還有空位。如果選中央偏後方的排數，5位可以坐在一起，請問您覺得如何呢？"
    },
    {
        "id": "sci_03",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "ぜひその席でお願いします。あと、人気の「極寒ラボ」の整理券もいただきたいのですが、子供たちも体験できますでしょうか。",
        "tts_text": "ぜひその席でお願いします。あと、人気の「極寒ラボ」の整理券もいただきたいのですが、子供たちも体験できますでしょうか。",
        "japanese_ruby": "ぜひその<ruby>席<rt>せき</rt></ruby>でお<ruby>願<rt>ねが</rt></ruby>いします。あと、<ruby>人気<rt>にんき</rt></ruby>の「<ruby>極寒<rt>ごっかん</rt></ruby>ラボ」の<ruby>整理券<rt>せいりけん</rt></ruby>もいただきたいのですが、<ruby>子供<rt>こども</rt></ruby>たちも<ruby>体験<rt>たいけん</rt></ruby>できますでしょうか。",
        "romaji": "Zehi sono seki de onegai shimasu. Ato, ninki no 'gokkan rabo' no seiriken mo itadakitai no desu ga, kodomotachi mo taiken dekimasu deshou ka.",
        "chinese": "那就麻煩幫我們劃那邊的位子。另外，我們也想領取人氣「極寒實驗室」的整理券，小朋友也能一起體驗嗎？"
    },
    {
        "id": "sci_04",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "プラネタリウムのチケットをお持ちであれば、極寒ラボの整理券もお配りできますよ。ただし、マイナス30度の極寒環境になりますので、未就学のお子様には貸出用の防寒着をしっかり着用していただく必要があります。",
        "tts_text": "プラネタリウムのチケットをお持ちであれば、極寒ラボの整理券もお配りできますよ。ただし、マイナス30度の極寒環境になりますので、未就学のお子様には貸出用の防寒着をしっかり着用していただく必要があります。",
        "japanese_ruby": "プラネタリウムのチケットをお<ruby>持<rt>も</rt></ruby>ちであれば、<ruby>極寒<rt>ごっかん</rt></ruby>ラボの<ruby>整理券<rt>せいりけん</rt></ruby>もお<ruby>配<rt>くば</rt></ruby>りできますよ。ただし、マイナス30<ruby>度<rt>ど</rt></ruby>の<ruby>極寒環境<rt>ごっかんかんきょう</rt></ruby>になりますので、<ruby>未就学<rt>みしゅうがく</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>には<ruby>貸出用<rt>かしだしよう</rt></ruby>の<ruby>防寒着<rt>ぼうかんぎ</rt></ruby>をしっかり<ruby>着用<rt>ちゃくよう</rt></ruby>していただく<ruby>必要<rt>ひつよう</rt></ruby>があります。",
        "romaji": "Puranetariumu no chiketto o omochi de areba, gokkan rabo no seiriken mo okubari dekimasu yo. Tadashi, mainasu sanjuudo no gokkan kankyou ni narimasu node, mishuugaku no okosama ni wa kashidashiyou no boukangi o shikkari chakuyou shite itadaku hitsuyou ga arimasu.",
        "chinese": "只要持有天象館門票，就可以為您發放極寒實驗室的整理券喔。不過裡面是零下30度的嚴寒環境，學齡前的小朋友必須確實穿上我們出借的防寒衣物喔。"
    },
    {
        "id": "sci_05",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "承知しました。暖かい上着も持参しています。実験の集合時間までに、どのあたりで待機していればいいですか。",
        "tts_text": "承知しました。暖かい上着も持参しています。実験の集合時間までに、どのあたりで待機していればいいですか。",
        "japanese_ruby": "<ruby>承知<rt>しょうち</rt></ruby>しました。<ruby>暖<rt>あたた</rt></ruby>かい<ruby>上着<rt>うわぎ</rt></ruby>も<ruby>持参<rt>じさん</rt></ruby>しています。<ruby>実験<rt>じっけん</rt></ruby>の<ruby>集合時間<rt>しゅうごうじかん</rt></ruby>までに、どのあたりで<ruby>待機<rt>たいき</rt></ruby>していればいいですか。",
        "romaji": "Shouchi shimashita. Atatakai uwagi mo jisan shite imasu. Jikken no shuugou jikan made ni, dono atari de taiki shite ireba ii desu ka.",
        "chinese": "明白了，我們也有自備保暖外套。在實驗集合時間之前，大概需要在何處等候呢？"
    },
    {
        "id": "sci_06",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "scenario": "名古屋科學館：天象館連號劃位 ＋ 極寒實驗室整理券",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "開始の10分前までに理工館5階のラボ前に直接お集まりください。スタッフが整理券を確認の上、順番にご案内いたします。",
        "tts_text": "開始の10分前までに理工館5階のラボ前に直接お集まりください。スタッフが整理券を確認の上、順番にご案内いたします。",
        "japanese_ruby": "<ruby>開始<rt>かいし</rt></ruby>の10<ruby>分前<rt>ふんまえ</rt></ruby>までに<ruby>理工館<rt>りこうかん</rt></ruby>5<ruby>階<rt>かい</rt></ruby>のラボ<ruby>前<rt>まえ</rt></ruby>に<ruby>直接<rt>ちょくせつ</rt></ruby>お<ruby>集<rt>あつ</rt></ruby>まりください。スタッフが<ruby>整理券<rt>せいりけん</rt></ruby>を<ruby>確認<rt>かくにん</rt></ruby>の<ruby>上<rt>うえ</rt></ruby>、<ruby>順番<rt>じゅんばん</rt></ruby>にご<ruby>案内<rt>あんない</rt></ruby>いたします。",
        "romaji": "Kaishi no juppunmae made ni rikoukan gokai no rabo-mae ni chokusetsu oatsumari kudasai. Sutaffu ga seiriken o kakunin no ue, junban ni goannai itashimasu.",
        "chinese": "請在開始前10分鐘直接到理工館5樓的實驗室前集合。工作人員確認整理券後，會依序引導各位入場。"
    },

    # ==========================================
    # UNIT: 鈴鹿賽道 (Suzuka Circuit)
    # ==========================================
    {
        "id": "suzu_01",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "すみません、子供たちにカートの運転を体験させたいのですが、年齢や学年によって一人で運転できるアトラクションは異なりますか。",
        "tts_text": "すみません、子供たちにカートの運転を体験させたいのですが、年齢や学年によって一人で運転できるアトラクションは異なりますか。",
        "japanese_ruby": "すみません、<ruby>子供<rt>こども</rt></ruby>たちにカートの<ruby>運転<rt>うんてん</rt></ruby>を<ruby>体験<rt>たいけん</rt></ruby>させたいのですが、<ruby>年齢<rt>ねんれい</rt></ruby>や<ruby>学年<rt>がくねん</rt></ruby>によって<ruby>一人<rt>ひとり</rt></ruby>で<ruby>運転<rt>うんてん</rt></ruby>できるアトラクションは<ruby>異<rt>こと</rt></ruby>なりますか。",
        "romaji": "Sumimasen, kodomotachi ni kaato no unten o taiken sasetai no desu ga, nenrei ya gakunen ni yotte hitori de unten dekiru atorakushon wa kotonarimasu ka.",
        "chinese": "不好意思，想讓孩子們體驗開卡丁車，依據年齡或年級不同，可以單獨駕駛的遊樂設施會有所不同嗎？"
    },
    {
        "id": "suzu_02",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、小学生以上のお子様でしたらお一人で運転していただけるコースが多いですが、未就学のお子様は中学生以上の同伴が必要な乗り物がございます。",
        "tts_text": "はい、小学生以上のお子様でしたらお一人で運転していただけるコースが多いですが、未就学のお子様は中学生以上の同伴が必要な乗り物がございます。",
        "japanese_ruby": "はい、<ruby>小学生以上<rt>しょうがくせいいじょう</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>でしたらお<ruby>一人<rt>ひとり</rt></ruby>で<ruby>運転<rt>うんてん</rt></ruby>していただけるコースが<ruby>多<rt>おお</rt></ruby>いですが、<ruby>未就学<rt>みしゅうがく</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>は<ruby>中学生以上<rt>ちゅうがくせいいじょう</rt></ruby>の<ruby>同伴<rt>どうはん</rt></ruby>が<ruby>必要<rt>ひつよう</rt></ruby>な<ruby>乗<rt>の</rt></ruby>り<ruby>物<rt>もの</rt></ruby>がございます。",
        "romaji": "Hai, shougakusei ijou no okosama deshitara ohitori de unten shite itadakeru koosu ga ooi desu ga, mishuugaku no okosama wa chuugakusei ijou no douhan ga hitsuyou na norimono ga gozaimasu.",
        "chinese": "是的，如果是小學生以上的話，大部分賽道都可以獨自駕駛；不過如果是學齡前幼童，部分設施則需要國中生以上的陪同者一起同乘喔。"
    },
    {
        "id": "suzu_03",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "分かりました。上の子は一人で挑戦させて、下の子には大人が一緒に乗ってサポートします。アトラクションをクリアした後にもらえるカードがあると聞いたのですが。",
        "tts_text": "分かりました。上の子は一人で挑戦させて、下の子には大人が一緒に乗ってサポートします。アトラクションをクリアした後にもらえるカードがあると聞いたのですが。",
        "japanese_ruby": "<ruby>分<rt>わ</rt></ruby>かりました。<ruby>上<rt>うえ</rt></ruby>の<ruby>子<rt>こ</rt></ruby>は<ruby>一人<rt>ひとり</rt></ruby>で<ruby>挑戦<rt>ちょうせん</rt></ruby>させて、<ruby>下<rt>した</rt></ruby>の<ruby>子<rt>こ</rt></ruby>には<ruby>大人<rt>おとな</rt></ruby>が<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>乗<rt>の</rt></ruby>ってサポートします。アトラクションをクリアした<ruby>後<rt>あと</rt></ruby>にもらえるカードがあると<ruby>聞<rt>き</rt></ruby>いたのですが。",
        "romaji": "Wakarimashita. Ue no ko wa hitori de chousen sasete, shita no ko ni wa otona ga issho ni notte sapooto shimasu. Atorakushon o kuria shita ato ni moraeru kaado ga aru to kiita no desu ga.",
        "chinese": "明白了。那就讓大孩子自己挑戰，小的孩子由大人陪同協助。聽說完成設施體驗後可以拿到一張合格卡對嗎？"
    },
    {
        "id": "suzu_04",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、運転後にスタッフから「ライセンスカード」をお渡しします。そのカードを持って「メンキョセンター」へ行かれますと、お子様のお顔写真入りの本格的な免許証にアップグレードできますよ。",
        "tts_text": "はい、運転後にスタッフから「ライセンスカード」をお渡しします。そのカードを持って「メンキョセンター」へ行かれますと、お子様のお顔写真入りの本格的な免許証にアップグレードできますよ。",
        "japanese_ruby": "はい、<ruby>運転後<rt>うんてんご</rt></ruby>にスタッフから「ライセンスカード」をお<ruby>渡<rt>わた</rt></ruby>しします。そのカードを<ruby>持<rt>も</rt></ruby>って「メンキョセンター」へ<ruby>行<rt>い</rt></ruby>かれますと、お<ruby>子様<rt>こさま</rt></ruby>のお<ruby>顔写真入<rt>かおじゃしんい</rt></ruby>りの<ruby>本格的<rt>ほんかくてき</rt></ruby>な<ruby>免許証<rt>めんきょしょう</rt></ruby>にアップグレードできますよ。",
        "romaji": "Hai, untengo ni sutaffu kara 'raisensu kaado' o owatashi shimasu. Sono kaado o motte 'menkyo sentaa' e ikaremasu to, okosama no okaojashin-iri no honkakuteki na menkyoshou ni appugureedo dekimasu yo.",
        "chinese": "是的，駕駛結束後工作人員會發給小朋友一張「合格證卡」。拿著那張卡到「駕照中心」，就可以升級製作成印有小朋友大頭貼的正式駕照卡喔。"
    },
    {
        "id": "suzu_05",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "それは子供たちがとても喜びそうです！顔写真の撮影にはどれくらい時間がかかりますか。",
        "tts_text": "それは子供たちがとても喜びそうです！顔写真の撮影にはどれくらい時間がかかりますか。",
        "japanese_ruby": "それは<ruby>子供<rt>こども</rt></ruby>たちがとても<ruby>喜<rt>よろこ</rt></ruby>びそうです！<ruby>顔写真<rt>かおじゃしん</rt></ruby>の<ruby>撮影<rt>さつえい</rt></ruby>にはどれくらい<ruby>時間<rt>じかん</rt></ruby>がかかりますか。",
        "romaji": "Sore wa kodomotachi ga totemo yorokobi sou desu! Kaojashin no satsuei ni wa dore kurai jikan ga kakarimasu ka.",
        "chinese": "那孩子們一定會非常高興！拍照製作大概需要花多少時間呢？"
    },
    {
        "id": "suzu_06",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "scenario": "鈴鹿賽道樂園：兒童駕訓體驗 ＋ 專屬駕照卡製作",
        "speaker": "B (工作人員)",
        "speaker_role": "staff",
        "japanese_raw": "混雑状況にもよりますが、撮影から発行まで1枚あたり5分ほどで仕上がりますよ。記念にぜひ立ち寄ってみてくださいね。",
        "tts_text": "混雑状況にもよりますが、撮影から発行まで1枚あたり5分ほどで仕上がりますよ。記念にぜひ立ち寄ってみてくださいね。",
        "japanese_ruby": "<ruby>混雑状況<rt>こんざつじょうきょう</rt></ruby>にもよりますが、<ruby>撮影<rt>さつえい</rt></ruby>から<ruby>発行<rt>はっこう</rt></ruby>まで1<ruby>枚<rt>まい</rt></ruby>あたり5<ruby>分<rt>ふん</rt></ruby>ほどで<ruby>仕上<rt>しあ</rt></ruby>がりますよ。<ruby>記念<rt>きねん</rt></ruby>にぜひ<ruby>立<rt>た</rt></ruby>ち<ruby>寄<rt>よ</rt></ruby>ってみてくださいね。",
        "romaji": "Konzatsu joukyou ni mo yorimasu ga, satsuei kara hakkou made ichimai atari gofun hodo de shiagarimasu yo. Kinen ni zehi tachiyotte mite kudasai ne.",
        "chinese": "雖然要視現場排隊情況而定，但從拍照到發卡一張大約5分鐘就能完成喔。非常適合作為紀念，請務必去看看喔。"
    },

    # ==========================================
    # UNIT: 特急交通 (Limited Express Train)
    # ==========================================
    {
        "id": "train_01",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "すみません、大人3名と子供2名で特急券を購入したいのですが、スーツケースが3個とベビーカーが1台あります。荷物を置けるスペースの近い席をお願いできますか。",
        "tts_text": "すみません、大人3名と子供2名で特急券を購入したいのですが、スーツケースが3個とベビーカーが1台あります。荷物を置けるスペースの近い席をお願いできますか。",
        "japanese_ruby": "すみません、<ruby>大人<rt>おとな</rt></ruby>3<ruby>名<rt>めい</rt></ruby>と<ruby>子供<rt>こども</rt></ruby>2<ruby>名<rt>めい</rt></ruby>で<ruby>特急券<rt>とっきゅうけん</rt></ruby>を<ruby>購入<rt>こうにゅう</rt></ruby>したいのですが、スーツケースが3<ruby>個<rt>こ</rt></ruby>とベビーカーが1<ruby>台<rt>だい</rt></ruby>あります。<ruby>荷物<rt>にもつ</rt></ruby>を<ruby>置<rt>お</rt></ruby>けるスペースの<ruby>近<rt>ちか</rt></ruby>い<ruby>席<rt>せき</rt></ruby>をお<ruby>願<rt>ねが</rt></ruby>いできますか。",
        "romaji": "Sumimasen, otona sanmei to kodomo nimei de tokkyuuken o kounyuu shitai no desu ga, suutsukeesu ga sanko to bebiikaa ga ichidai arimasu. Nimotsu o okeru supeesu no chikai seki o onegai dekimasu ka.",
        "chinese": "不好意思，我們大人3位、小孩2位想買特急車票，但我們有3個大行李箱和1台嬰兒車。可以幫我們安排靠近行李置放空間的座位嗎？"
    },
    {
        "id": "train_02",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "B (站務員)",
        "speaker_role": "staff",
        "japanese_raw": "かしこまりました。各車両の最後列の座席の後ろに、大型荷物を置けるスペースがございます。そちらの近くで、前後2列にお取りいたしましょうか。",
        "tts_text": "かしこまりました。各車両の最後列の座席の後ろに、大型荷物を置けるスペースがございます。そちらの近くで、前後2列にお取りいたしましょうか。",
        "japanese_ruby": "かしこまりました。各<ruby>車両<rt>しゃりょう</rt></ruby>の<ruby>最後列<rt>さいこうれつ</rt></ruby>の<ruby>座席<rt>ざせき</rt></ruby>の<ruby>後<rt>うし</rt></ruby>ろに、<ruby>大型荷物<rt>おおがたにもつ</rt></ruby>を<ruby>置<rt>お</rt></ruby>けるスペースがございます。そちらの<ruby>近<rt>ちか</rt></ruby>くで、<ruby>前後<rt>ぜんご</rt></ruby>2<ruby>列<rt>れつ</rt></ruby>にお<ruby>取<rt>と</rt></ruby>りいたしましょうか。",
        "romaji": "Kashikomarimashita. Kaku sharyou no saikouretsu no zaseki no ushiro ni, oogata nimotsu o okeru supeesu ga gozaimasu. Sochira no chikaku de, zengo niretsu ni otori itashimashou ka.",
        "chinese": "明白了。每節車廂最後一排座位的後面，有放置大型行李的空間。幫您劃靠近那邊的前後兩排座位好嗎？"
    },
    {
        "id": "train_03",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "助かります。座席をくるっと回転させて、4人で向かい合わせのボックス席のようにすることはできますでしょうか。",
        "tts_text": "助かります。座席をくるっと回転させて、4人で向かい合わせのボックス席のようにすることはできますでしょうか。",
        "japanese_ruby": "<ruby>助<rt>たす</rt></ruby>かります。<ruby>座席<rt>ざせき</rt></ruby>をくるっと<ruby>回転<rt>かいてん</rt></ruby>させて、4<ruby>人<rt>にん</rt></ruby>で<ruby>向<rt>む</rt></ruby>かい<ruby>合<rt>あ</rt></ruby>わせのボックス<ruby>席<rt>せき</rt></ruby>のようにすることはできますでしょうか。",
        "romaji": "Tasukarimasu. Zaseki o kurutto kaiten sasete, yonin de mukaiawase no bokkusu-seki no you ni suru koto wa dekimasu deshou ka.",
        "chinese": "幫大忙了。請問座椅可以旋轉過來，讓其中4個人面對面像包廂座位那樣坐嗎？"
    },
    {
        "id": "train_04",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "B (站務員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、足元のペダルを踏んでいただくことで、シートを簡単に回転させてご利用いただけますよ。",
        "tts_text": "はい、足元のペダルを踏んでいただくことで、シートを簡単に回転させてご利用いただけますよ。",
        "japanese_ruby": "はい、<ruby>足元<rt>あしもと</rt></ruby>のペダルを<ruby>踏<rt>ふ</rt></ruby>んでいただくことで、シートを<ruby>簡単<rt>かんたん</rt></ruby>に<ruby>回転<rt>かいてん</rt></ruby>させてご<ruby>利用<rt>りよう</rt></ruby>いただけますよ。",
        "romaji": "Hai, ashimoto no pedaru o funde itadaku koto de, shiito o kantan ni kaiten sasete goriyou itadakemasu yo.",
        "chinese": "可以的，只要踩下腳邊的踏板，就可以很輕鬆地將座椅旋轉過來使用喔。"
    },
    {
        "id": "train_05",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "それなら子供たちの様子も見やすくて安心ですね。ベビーカーはたたんで足元に置いたほうがいいですか。",
        "tts_text": "それなら子供たちの様子も見やすくて安心ですね。ベビーカーはたたんで足元に置いたほうがいいですか。",
        "japanese_ruby": "それなら<ruby>子供<rt>こども</rt></ruby>たちの<ruby>様子<rt>ようす</rt></ruby>も<ruby>見<rt>み</rt></ruby>やすくて<ruby>安心<rt>あんしん</rt></ruby>ですね。ベビーカーはたたんで<ruby>足元<rt>あしもと</rt></ruby>に<ruby>置<rt>お</rt></ruby>いたほうがいいですか。",
        "romaji": "Sorenara kodomotachi no yousu mo miyasukute anshin desu ne. Bebiikaa wa tatande ashimoto ni oita hou ga ii desu ka.",
        "chinese": "那樣的話方便照看孩子，安心多了。嬰兒推車建議折疊起來放在腳邊比較好嗎？"
    },
    {
        "id": "train_06",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "scenario": "特急列車：5人同行劃位 ＋ 旋轉座椅與大行李",
        "speaker": "B (站務員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、通路をふさがないように折りたたんでいただき、最後列のスペースか、お足元に収めていただければ幸いです。どうぞお気をつけていってらっしゃいませ。",
        "tts_text": "はい、通路をふさがないように折りたたんでいただき、最後列のスペースか、お足元に収めていただければ幸いです。どうぞお気をつけていってらっしゃいませ。",
        "japanese_ruby": "はい、<ruby>通路<rt>つうろ</rt></ruby>をふさがないように<ruby>折<rt>お</rt></ruby>りたたんでいただき、<ruby>最後列<rt>さいこうれつ</rt></ruby>のスペースか、お<ruby>足元<rt>あしもと</rt></ruby>に<ruby>収<rt>おさ</rt></ruby>めていただければ<ruby>幸<rt>さいわ</rt></ruby>いです。どうぞお<ruby>気<rt>き</rt></ruby>をつけていってらっしゃいませ。",
        "romaji": "Hai, tsuuro o fusaganai you ni oritatande itadaki, saikouretsu no supeesu ka, oashimoto ni osamete itadakereba saiwai desu. Douzo oki o tsukete itterasshaimase.",
        "chinese": "是的，為了不擋到走道，麻煩請將推車折疊，放在最後一排的空間或您自己的腳邊即可。祝各位旅途平安愉快！"
    },

    # ==========================================
    # UNIT: 名古屋美食 (Nagoya Gourmet & Dining)
    # ==========================================
    {
        "id": "dine_01",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "すみません、大人3人と子供2人の合計5名なのですが、今すぐ入れそうなお席はございますか。できれば子供が落ち着いて座れる掘りごたつか、広めのテーブル席が希望です。",
        "tts_text": "すみません、大人3人と子供2人の合計5名なのですが、今すぐ入れそうなお席はございますか。できれば子供が落ち着いて座れる掘りごたつか、広めのテーブル席が希望です。",
        "japanese_ruby": "すみません、<ruby>大人<rt>おとな</rt></ruby>3<ruby>人<rt>にん</rt></ruby>と<ruby>子供<rt>こども</rt></ruby>2<ruby>人<rt>にん</rt></ruby>の<ruby>合計<rt>ごうけい</rt></ruby>5<ruby>名<rt>めい</rt></ruby>なのですが、<ruby>今<rt>いま</rt></ruby>すぐ<ruby>入<rt>はい</rt></ruby>れそうなお<ruby>席<rt>せき</rt></ruby>はございますか。できれば<ruby>子供<rt>こども</rt></ruby>が<ruby>落<rt>お</rt></ruby>ち<ruby>着<rt>つ</rt></ruby>いて<ruby>座<rt>すわ</rt></ruby>れる<ruby>掘<rt>ほ</rt></ruby>りごたつか、<ruby>広<rt>ひろ</rt></ruby>めのテーブル<ruby>席<rt>せき</rt></ruby>が<ruby>希望<rt>きぼう</rt></ruby>です。",
        "romaji": "Sumimasen, otona sannin to kodomo futari no goukei gomei nano desu ga, ima sugu hairesou na oseki wa gozaimasu ka. Dekireba kodomo ga ochitsuite suwareru horigotatsu ka, hirome no teeburu-seki ga kibou desu.",
        "chinese": "不好意思，我們大人3位加小孩2位總共5位，請問現在有位子能入座嗎？希望是能讓孩子坐得比較安穩的掘りごたつ（下嵌式暖桌榻榻米）或是寬敞一點的桌位。"
    },
    {
        "id": "dine_02",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、ちょうど奥のお座敷（掘りごたつ席）が空いておりますので、すぐにご案内できますよ。靴を脱いでお上がりいただけます。",
        "tts_text": "はい、ちょうど奥のお座敷（掘りごたつ席）が空いておりますので、すぐにご案内できますよ。靴を脱いでお上がりいただけます。",
        "japanese_ruby": "はい、ちょうど<ruby>奥<rt>おく</rt></ruby>のお<ruby>座敷<rt>ざしき</rt></ruby>（<ruby>掘<rt>ほ</rt></ruby>りごたつ<ruby>席<rt>せき</rt></ruby>）が<ruby>空<rt>あ</rt></ruby>いておりますので、すぐにご<ruby>案内<rt>あんない</rt></ruby>できますよ。<ruby>靴<rt>くつ</rt></ruby>を<ruby>脱<rt>ぬ</rt></ruby>いでお<ruby>上<rt>あ</rt></ruby>がりいただけます。",
        "romaji": "Hai, choudo oku no ozashiki (horigotatsu-seki) ga aite orimasu node, sugu ni goannai dekimasu yo. Kutsu o nuide oagari itadakemasu.",
        "chinese": "有的，剛好裡面包廂的榻榻米座位有空位，現在馬上為您帶位。請脫鞋入座。"
    },
    {
        "id": "dine_03",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "ありがとうございます。あと、子供用のお椀とフォーク、スプーンを2セットお借りできますでしょうか。",
        "tts_text": "ありがとうございます。あと、子供用のお椀とフォーク、スプーンを2セットお借りできますでしょうか。",
        "japanese_ruby": "ありがとうございます。あと、<ruby>子供用<rt>こどもよう</rt></ruby>のお<ruby>椀<rt>わん</rt></ruby>とフォーク、スプーンを2セットお<ruby>借<rt>か</rt></ruby>りできますでしょうか。",
        "romaji": "Arigatou gozaimasu. Ato, kodomoyou no owan to fooku, supuun o nisetto okari dekimasu deshou ka.",
        "chinese": "非常感謝。另外，方便借我們2套兒童專用的小碗、叉子和湯匙嗎？"
    },
    {
        "id": "dine_04",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "japanese_raw": "かしこまりました。お子様用の食器セットとお水をお持ちいたしますね。もし食べこぼしがご心配でしたら、紙エプロンもご用意できますがいかがですか。",
        "tts_text": "かしこまりました。お子様用の食器セットとお水をお持ちいたしますね。もし食べこぼしがご心配でしたら、紙エプロンもご用意できますがいかがですか。",
        "japanese_ruby": "かしこまりました。お<ruby>子様用<rt>こさまよう</rt></ruby>の<ruby>食器<rt>しょっき</rt></ruby>セットとお<ruby>水<rt>みず</rt></ruby>をお<ruby>持<rt>も</rt></ruby>ちいたしますね。もし<ruby>食<rt>た</rt></ruby>べこぼしがご<ruby>心配<rt>しんぱい</rt></ruby>でしたら、<ruby>紙<rt>かみ</rt></ruby>エプロンもご<ruby>用意<rt>ようい</rt></ruby>できますがいかがですか。",
        "romaji": "Kashikomarimashita. Okosamayou no shokki setto to omizu o omochi itashimasu ne. Moshi tabekoboshi ga goshinpai deshitara, kami epuron mo goyoui dekimasu ga ikaga desu ka.",
        "chinese": "沒問題。馬上為您送上兒童餐具組與開水。如果擔心小朋友弄髒衣服，我們也有紙圍兜可以提供，請問需要嗎？"
    },
    {
        "id": "dine_05",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "japanese_raw": "助かります、ぜひお願いします！あと、こちらのひつまぶしを「大盛り」で頼んで、子供たちと分け合って食べてもよろしいでしょうか。",
        "tts_text": "助かります、ぜひお願いします！あと、こちらのひつまぶしを「大盛り」で頼んで、子供たちと分け合って食べてもよろしいでしょうか。",
        "japanese_ruby": "<ruby>助<rt>たす</rt></ruby>かります、ぜひお<ruby>願<rt>ねが</rt></ruby>いします！あと、こちらのひつまぶしを「<ruby>大盛<rt>おおも</rt></ruby>り」で<ruby>頼<rt>たの</rt></ruby>んで、<ruby>子供<rt>こども</rt></ruby>たちと<ruby>分<rt>わ</rt></ruby>け<ruby>合<rt>あ</rt></ruby>って<ruby>食<rt>た</rt></ruby>べてもよろしいでしょうか。",
        "romaji": "Tasukarimasu, zehi onegai shimasu! Ato, kochira no hitsumabushi o 'oomori' de tanonde, kodomotachi to wakeatte tabete mo yoroshii deshou ka.",
        "chinese": "太感謝了，請務必給我們！另外，如果我們把這道鰻魚飯三吃點「加大份量」，分給小朋友一起吃是可以的嗎？"
    },
    {
        "id": "dine_06",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "scenario": "名古屋美食：5人榻榻米座席 ＋ 鰻魚飯大盛分食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "japanese_raw": "はい、もちろん大丈夫ですよ。お茶漬け用のお出汁や薬味も追加でお持ちできますので、足りなくなりましたらご遠慮なくお呼びくださいね。",
        "tts_text": "はい、もちろん大丈夫ですよ。お茶漬け用のお出汁や薬味も追加でお持ちできますので、足りなくなりましたらご遠慮なくお呼びくださいね。",
        "japanese_ruby": "はい、もちろん<ruby>大丈夫<rt>だいじょうぶ</rt></ruby>ですよ。お<ruby>茶漬<rt>ちゃづ</rt></ruby>け<ruby>用<rt>よう</rt></ruby>のお<ruby>出汁<rt>だし</rt></ruby>や<ruby>薬味<rt>やくみ</rt></ruby>も<ruby>追加<rt>ついか</rt></ruby>でお<ruby>持<rt>も</rt></ruby>ちできますので、<ruby>足<rt>た</rt></ruby>りなくなりましたらご<ruby>遠慮<rt>えんりょ</rt></ruby>なくお<ruby>呼<rt>よ</rt></ruby>びくださいね。",
        "romaji": "Hai, mochiron daijoubu desu yo. Ochazukeyou no odashi ya yakumi mo tsuika de omochi dekimasu node, tarinaku narimashitara goenryo naku oyobi kudasai ne.",
        "chinese": "是的，當然完全沒問題喔。茶泡飯用的高湯和蔥花芥末配料都可以再免費追加，如果不夠的話請不用客氣，隨時叫我們喔。"
    }
]

async def generate_sentence_audio(item, audio_dir, sem):
    async with sem:
        s_id = item["id"]
        text = item.get("tts_text") or item["japanese_raw"]
        speaker_role = item.get("speaker_role", "user")
        voice = "ja-JP-KeitaNeural" if speaker_role == "user" else "ja-JP-NanamiNeural"
        
        normal_file = os.path.join(audio_dir, f"{s_id}.mp3")
        slow_file = os.path.join(audio_dir, f"{s_id}_slow.mp3")
        
        if not os.path.exists(normal_file):
            try:
                c1 = edge_tts.Communicate(text=text, voice=voice, rate="+0%")
                await c1.save(normal_file)
                print(f"[{s_id}] Generated Normal")
            except Exception as e:
                print(f"[{s_id}] Normal error: {e}")
                
        if not os.path.exists(slow_file):
            try:
                c2 = edge_tts.Communicate(text=text, voice=voice, rate="-25%")
                await c2.save(slow_file)
                print(f"[{s_id}] Generated Slow")
            except Exception as e:
                print(f"[{s_id}] Slow error: {e}")

async def main():
    json_path = "sentences.json"
    audio_dir = "audio"
    os.makedirs(audio_dir, exist_ok=True)
    
    with open(json_path, "r", encoding="utf-8") as f:
        existing = json.load(f)
        
    existing_ids = set(s["id"] for s in existing)
    to_add = [s for s in NEW_SENTENCES if s["id"] not in existing_ids]
    
    combined = existing + to_add
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(combined, f, ensure_ascii=False, indent=2)
    print(f"Updated sentences.json: total {len(combined)} sentences.")
    
    print(f"Generating audio for {len(to_add)} new sentences...")
    sem = asyncio.Semaphore(5)
    tasks = [generate_sentence_audio(item, audio_dir, sem) for item in to_add]
    await asyncio.gather(*tasks)
    print("All audio generated successfully!")

if __name__ == "__main__":
    asyncio.run(main())
