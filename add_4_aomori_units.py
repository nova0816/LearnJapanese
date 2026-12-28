import os
import re
import json
import asyncio
import subprocess
from concurrent.futures import ThreadPoolExecutor
import edge_tts
import imageio_ffmpeg

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
MALE_GAIN_DB = 1.84
FEMALE_GAIN_DB = -1.17

NEW_TURNS = [
    # =====================================================
    # UNIT 12: 小牧機場國內線報到 (FDA 367 飛青森)
    # =====================================================
    {
        "id": "flight_01",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "すみません、青森行きのチェックインをお願いします。",
                "tts_text": "すみません、青森行きのチェックインをお願いします。",
                "japanese_ruby": "すみません、<ruby>青森<rt>あおもり</rt></ruby><ruby>行<rt>ゆ</rt></ruby>きのチェックインをお<ruby>願<rt>ねが</rt></ruby>いします。",
                "romaji": "Sumimasen, Aomori-yuki no chekkuin o onegai shimasu.",
                "chinese": "不好意思，我想辦理飛往青森的報到。"
            },
            {
                "japanese_raw": "大人3人と子供2人です。",
                "tts_text": "大人3人と子供2人です。",
                "japanese_ruby": "<ruby>大人<rt>おとな</rt></ruby>3<ruby>人<rt>にん</rt></ruby>と<ruby>子供<rt>こども</rt></ruby>2<ruby>人<rt>ふたり</rt></ruby>です。",
                "romaji": "Otona sannin to kodomo futari desu.",
                "chinese": "我們是 3 個大人和 2 個小孩。"
            }
        ]
    },
    {
        "id": "flight_02",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "かしこまりました。",
                "tts_text": "かしこまりました。",
                "japanese_ruby": "かしこまりました。",
                "romaji": "Kashikomarimashita.",
                "chinese": "好的，沒問題。"
            },
            {
                "japanese_raw": "予約番号かQRコードを見せていただけますか。",
                "tts_text": "予約番号かQRコードを見せていただけますか。",
                "japanese_ruby": "<ruby>予約<rt>よやく</rt></ruby><ruby>番号<rt>ばんごう</rt></ruby>かQRコードを<ruby>見<rt>み</rt></ruby>せていただけますか。",
                "romaji": "Yoyaku bangou ka kyuu-aaru koodo o misete itadakemasu ka.",
                "chinese": "可以請您出示預約號碼或 QR Code 嗎？"
            }
        ]
    },
    {
        "id": "flight_03",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "はい、こちらです。",
                "tts_text": "はい、こちらです。",
                "japanese_ruby": "はい、こちらです。",
                "romaji": "Hai, kochira desu.",
                "chinese": "好的，在這裡。"
            },
            {
                "japanese_raw": "スーツケースを3つ預けたいのですが、ベビーカーも大丈夫ですか。",
                "tts_text": "スーツケースを3つ預けたいのですが、ベビーカーも大丈夫ですか。",
                "japanese_ruby": "スーツケースを3つ<ruby>預<rt>あず</rt></ruby>けたいのですが、ベビーカーも<ruby>大丈夫<rt>だいじょうぶ</rt></ruby>ですか。",
                "romaji": "Suutsukeesu o mittsu azuketai no desu ga, bebiikaa mo daijoubu desu ka.",
                "chinese": "我想托運 3 個行李箱，請問嬰兒車也可以托運嗎？"
            }
        ]
    },
    {
        "id": "flight_04",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、ベビーカーは無料で預けられますよ。",
                "tts_text": "はい、ベビーカーは無料で預けられますよ。",
                "japanese_ruby": "はい、ベビーカーは<ruby>無料<rt>むりょう</rt></ruby>で<ruby>預<rt>あず</rt></ruby>けられますよ。",
                "romaji": "Hai, bebiikaa wa muryou de azukeraremasu yo.",
                "chinese": "可以的，嬰兒車可以免費托運喔。"
            },
            {
                "japanese_raw": "搭乗口までお使いになりますか。",
                "tts_text": "搭乗口までお使いになりますか。",
                "japanese_ruby": "<ruby>搭乗口<rt>とうじょうぐち</rt></ruby>までお<ruby>使<rt>つか</rt></ruby>いになりますか。",
                "romaji": "Toujouguchi made otsukai ni narimasu ka.",
                "chinese": "請問您要推到登機門前再交給我們嗎？"
            }
        ]
    },
    {
        "id": "flight_05",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "はい、搭乗口で預けたいです。",
                "tts_text": "はい、搭乗口で預けたいです。",
                "japanese_ruby": "はい、<ruby>搭乗口<rt>とうじょうぐち</rt></ruby>で<ruby>預<rt>あず</rt></ruby>けたいです。",
                "romaji": "Hai, toujouguchi de azuketai desu.",
                "chinese": "是的，我想在登機門托運。"
            },
            {
                "japanese_raw": "あと、青森は雪ですが、飛行機は遅れませんか。",
                "tts_text": "あと、青森は雪ですが、飛行機は遅れませんか。",
                "japanese_ruby": "あと、<ruby>青森<rt>あおもり</rt></ruby>は<ruby>雪<rt>ゆき</rt></ruby>ですが、<ruby>飛行機<rt>ひこうき</rt></ruby>は<ruby>遅<rt>おく</rt></ruby>れませんか。",
                "romaji": "Ato, Aomori wa yuki desu ga, hikouki wa okuremasen ka.",
                "chinese": "另外，青森在下雪，請問班機不會延誤嗎？"
            }
        ]
    },
    {
        "id": "flight_06",
        "category": "國內線搭機",
        "dialogue_id": "domestic_flight",
        "scenario": "國內線搭機：小牧機場 FDA 報到 ＋ 行李與嬰兒車托運",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "今のところ、予定通り17時20分に出発しますよ。",
                "tts_text": "今のところ、予定通り17時20分に出発しますよ。",
                "japanese_ruby": "<ruby>今<rt>いま</rt></ruby>のところ、<ruby>予定通<rt>よていどお</rt></ruby>り17<ruby>時<rt>じ</rt></ruby>20<ruby>分<rt>ぷん</rt></ruby>に<ruby>出発<rt>しゅっぱつ</rt></ruby>しますよ。",
                "romaji": "Ima no tokoro, yotei doori jyuushichiji nijuppun ni shuppatsu shimasu yo.",
                "chinese": "目前為止，預計會照原定時間在 17 點 20 分起飛喔。"
            },
            {
                "japanese_raw": "17時までに保安検査を通ってくださいね。",
                "tts_text": "17時までに保安検査を通ってくださいね。",
                "japanese_ruby": "17<ruby>時<rt>じ</rt></ruby>までに<ruby>保安検査<rt>ほあんけんさ</rt></ruby>を<ruby>通<rt>とお</rt></ruby>ってくださいね。",
                "romaji": "Jyuushichiji made ni hoankensa o tootte kudasai ne.",
                "chinese": "請務必在 17 點以前通過安檢喔。"
            }
        ]
    },

    # =====================================================
    # UNIT 13: 星野奧入瀨 Keiryu-BASE 報到
    # =====================================================
    {
        "id": "oirase_01",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "すみません、明日のツアーの確認をお願いします。",
                "tts_text": "すみません、明日のツアーの確認をお願いします。",
                "japanese_ruby": "すみません、<ruby>明日<rt>あした</rt></ruby>のツアーの<ruby>確認<rt>かくにん</rt></ruby>をお<ruby>願<rt>ねが</rt></ruby>いします。",
                "romaji": "Sumimasen, ashita no tsuaa no kakunin o onegai shimasu.",
                "chinese": "不好意思，我想確認明天的導覽行程。"
            },
            {
                "japanese_raw": "9時半の雪靴ウォークと、13時のバスツアーを予約しました。",
                "tts_text": "9時半の雪靴ウォークと、13時のバスツアーを予約しました。",
                "japanese_ruby": "9<ruby>時半<rt>じはん</rt></ruby>の<ruby>雪靴<rt>ゆきぐつ</rt></ruby>ウォークと、13<ruby>時<rt>じ</rt></ruby>のバスツアーを<ruby>予約<rt>よやく</rt></ruby>しました。",
                "romaji": "Kujihan no yukigutsu wooku to, jyuusanji no basutsuaa o yoyaku shimashita.",
                "chinese": "我預約了 9 點半的雪鞋健行，以及 13 點的溪流巴士之旅。"
            }
        ]
    },
    {
        "id": "oirase_02",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "B (職員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、5名様でご予約を確認できました。",
                "tts_text": "はい、5名様でご予約を確認できました。",
                "japanese_ruby": "はい、5<ruby>名様<rt>めいさま</rt></ruby>でご<ruby>予約<rt>よやく</rt></ruby>を<ruby>確認<rt>かくにん</rt></ruby>できました。",
                "romaji": "Hai, gomeisama de goyoyaku o kakunin dekimashita.",
                "chinese": "好的，已確認到您 5 位的預約了。"
            },
            {
                "japanese_raw": "明日の朝、9時15分までにこちらへお集まりください。",
                "tts_text": "明日の朝、9時15分までにこちらへお集まりください。",
                "japanese_ruby": "<ruby>明日<rt>あした</rt></ruby>の<ruby>朝<rt>あさ</rt></ruby>、9<ruby>時<rt>じ</rt></ruby>15<ruby>分<rt>ふん</rt></ruby>までにこちらへお<ruby>集<rt>あつ</rt></ruby>まりください。",
                "romaji": "Ashita no asa, kuji jyuugofun made ni kochira e oatsumari kudasai.",
                "chinese": "明天早上請於 9 點 15 分前在這裡集合。"
            }
        ]
    },
    {
        "id": "oirase_03",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "分かりました。",
                "tts_text": "分かりました。",
                "japanese_ruby": "<ruby>分<rt>わ</rt></ruby>かりました。",
                "romaji": "Wakarimashita.",
                "chinese": "我明白了。"
            },
            {
                "japanese_raw": "子供用のスノーブーツと手袋を借りられますか。",
                "tts_text": "子供用のスノーブーツと手袋を借りられますか。",
                "japanese_ruby": "<ruby>子供用<rt>こどもよう</rt></ruby>のスノーブーツと<ruby>手袋<rt>てぶくろ</rt></ruby>を<ruby>借<rt>か</rt></ruby>りられますか。",
                "romaji": "Kodomoyou no sunoobuutsu to tebukuro o kariraremasu ka.",
                "chinese": "請問可以租借小朋友用的雪靴和手套嗎？"
            }
        ]
    },
    {
        "id": "oirase_04",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "B (職員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、無料で貸し出ししていますよ。",
                "tts_text": "はい、無料で貸し出ししていますよ。",
                "japanese_ruby": "はい、<ruby>無料<rt>むりょう</rt></ruby>で<ruby>貸<rt>か</rt></ruby>し<ruby>出<rt>だ</rt></ruby>ししていますよ。",
                "romaji": "Hai, muryou de kashidashi shite imasu yo.",
                "chinese": "可以的，我們免費提供租借喔。"
            },
            {
                "japanese_raw": "お子様の靴のサイズは何センチですか。",
                "tts_text": "お子様の靴のサイズは、なんセンチですか。",
                "japanese_ruby": "お<ruby>子様<rt>こさま</rt></ruby>の<ruby>靴<rt>くつ</rt></ruby>のサイズは<ruby>何<rt>なん</rt></ruby>センチですか。",
                "romaji": "Okosama no kutsu no saizu wa nansenchi desu ka.",
                "chinese": "請問小朋友的鞋子尺寸是幾公分呢？"
            }
        ]
    },
    {
        "id": "oirase_05",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "上の子は20センチ、下の子は17センチです。",
                "tts_text": "上の子は20センチ、下の子は17センチです。",
                "japanese_ruby": "<ruby>上<rt>うえ</rt></ruby>の<ruby>子<rt>こ</rt></ruby>は20センチ、<ruby>下<rt>した</rt></ruby>の<ruby>子<rt>こ</rt></ruby>は17センチです。",
                "romaji": "Ue no ko wa nijissenchi, shita no ko wa jyuunanasenchi desu.",
                "chinese": "大的小孩是 20 公分，小的小孩是 17 公分。"
            },
            {
                "japanese_raw": "今ここでサイズを試してもいいですか。",
                "tts_text": "今ここでサイズを試してもいいですか。",
                "japanese_ruby": "<ruby>今<rt>いま</rt></ruby>ここでサイズを<ruby>試<rt>ため</rt></ruby>してもいいですか。",
                "romaji": "Ima koko de saizu o tameshite mo ii desu ka.",
                "chinese": "現在可以在這裡先試穿尺寸嗎？"
            }
        ]
    },
    {
        "id": "oirase_06",
        "category": "奧入瀨活動",
        "dialogue_id": "oirase_base",
        "scenario": "星野奧入瀨：Keiryu-BASE 雪鞋健行報到 ＋ 裝備租借",
        "speaker": "B (職員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、もちろんどうぞ。",
                "tts_text": "はい、もちろんどうぞ。",
                "japanese_ruby": "はい、もちろんどうぞ。",
                "romaji": "Hai, mochiron douzo.",
                "chinese": "好的，當然沒問題請試穿。"
            },
            {
                "japanese_raw": "明日はとても寒いので、厚い靴下をはいて来てくださいね。",
                "tts_text": "明日はとても寒いので、厚い靴下をはいて来てくださいね。",
                "japanese_ruby": "<ruby>明日<rt>あした</rt></ruby>はとても<ruby>寒<rt>さむ</rt></ruby>いので、<ruby>厚<rt>あつ</rt></ruby>い<ruby>靴下<rt>くつした</rt></ruby>をはいて<ruby>来<rt>き</rt></ruby>てくださいね。",
                "romaji": "Ashita wa totemo samui node, atsui kutsushita o haite kite kudasai ne.",
                "chinese": "明天非常冷，請記得穿厚襪子過來喔。"
            }
        ]
    },

    # =====================================================
    # UNIT 14: 星野雪景溫泉＆蘋果廚房自助餐
    # =====================================================
    {
        "id": "onsen_01",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "すみません、今日の夕食の時間を予約したいです。",
                "tts_text": "すみません、今日の夕食の時間を予約したいです。",
                "japanese_ruby": "すみません、<ruby>今日<rt>きょう</rt></ruby>の<ruby>夕食<rt>ゆうしょく</rt></ruby>の<ruby>時間<rt>じかん</rt></ruby>を<ruby>予約<rt>よやく</rt></ruby>したいです。",
                "romaji": "Sumimasen, kyou no yuushoku no jikan o yoyaku shitai desu.",
                "chinese": "不好意思，我想預約今天的晚餐時段。"
            },
            {
                "japanese_raw": "青森りんごキッチンは、18時から空いていますか。",
                "tts_text": "青森りんごキッチンは、18時からあいていますか。",
                "japanese_ruby": "<ruby>青森<rt>あおもり</rt></ruby>りんごキッチンは、18<ruby>時<rt>じ</rt></ruby>から<ruby>空<rt>あ</rt></ruby>いていますか。",
                "romaji": "Aomori Ringo Kicchin wa, jyuuhachiji kara aite imasu ka.",
                "chinese": "請問「青森蘋果廚房」18 點還有空位嗎？"
            }
        ]
    },
    {
        "id": "onsen_02",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、18時から5名様でお席をご用意できますよ。",
                "tts_text": "はい、18時から5名様でお席をご用意できますよ。",
                "japanese_ruby": "はい、18<ruby>時<rt>じ</rt></ruby>から5<ruby>名様<rt>めいさま</rt></ruby>でお<ruby>席<rt>せき</rt></ruby>をご<ruby>用意<rt>ようい</rt></ruby>できますよ。",
                "romaji": "Hai, jyuuhachiji kara gomeisama de oseki o goyoui dekimasu yo.",
                "chinese": "好的，可以為您 5 位安排 18 點的座位喔。"
            },
            {
                "japanese_raw": "お子様用の椅子も準備しておきますね。",
                "tts_text": "お子様用の椅子も準備しておきますね。",
                "japanese_ruby": "お<ruby>子様用<rt>こさまよう</rt></ruby>の<ruby>椅子<rt>いす</rt></ruby>も<ruby>準備<rt>じゅんび</rt></ruby>しておきますね。",
                "romaji": "Okosamayou no isu mo junbi shite okimasu ne.",
                "chinese": "我們也會先幫您準備好兒童座椅喔。"
            }
        ]
    },
    {
        "id": "onsen_03",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "ありがとうございます。",
                "tts_text": "ありがとうございます。",
                "japanese_ruby": "ありがとうございます。",
                "romaji": "Arigatou gozaimasu.",
                "chinese": "謝謝您。"
            },
            {
                "japanese_raw": "あと、大浴場の雪見温泉について聞きたいのですが、子供は何歳まで一緒に入れますか。",
                "tts_text": "あと、大浴場の雪見温泉について聞きたいのですが、子供は、なんさいまで一緒にハイれますか。",
                "japanese_ruby": "あと、<ruby>大浴場<rt>だいよくじょう</rt></ruby>の<ruby>雪見<rt>ゆきみ</rt></ruby><ruby>温泉<rt>おんせん</rt></ruby>について<ruby>聞<rt>き</rt></ruby>きたいのですが、<ruby>子供<rt>こども</rt></ruby>は<ruby>何歳<rt>なんさい</rt></ruby>まで<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>入<rt>はい</rt></ruby>れますか。",
                "romaji": "Ato, daiyokujou no yukimi onsen ni tsuite kikitai no desu ga, kodomo wa nansai made issho ni hairemasu ka.",
                "chinese": "另外我想問大浴場的雪景溫泉，小朋友幾歲以下可以跟異性家長一起進去泡呢？"
            }
        ]
    },
    {
        "id": "onsen_04",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "青森県のルールで、6歳以下のお子様なら一緒に入れますよ。",
                "tts_text": "青森県のルールで、6歳以下のお子様なら一緒にハイれますよ。",
                "japanese_ruby": "<ruby>青森県<rt>あおもりけん</rt></ruby>のルールで、6<ruby>歳<rt>さい</rt></ruby><ruby>以下<rt>いか</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>なら<ruby>一緒<rt>いっしょ</rt></ruby>に<ruby>入<rt>はい</rt></ruby>れますよ。",
                "romaji": "Aomori-ken no ruuru de, rokusai ika no okosama nara issho ni hairemasu yo.",
                "chinese": "依照青森縣的規定，6 歲以下的小朋友可以一起進去喔。"
            },
            {
                "japanese_raw": "7歳以上のお子様は、男湯と女湯に分かれてご利用ください。",
                "tts_text": "7歳以上のお子様は、男湯と女湯に分かれてご利用ください。",
                "japanese_ruby": "7<ruby>歳<rt>さい</rt></ruby><ruby>以上<rt>いじょう</rt></ruby>のお<ruby>子様<rt>こさま</rt></ruby>は、<ruby>男湯<rt>おとこゆ</rt></ruby>と<ruby>女湯<rt>おんなゆ</rt></ruby>に<ruby>分<rt>わ</rt></ruby>かれてご<ruby>利用<rt>りよう</rt></ruby>ください。",
                "romaji": "Nanasai ijou no okosama wa, otokoyu to onnayu ni wakarete goriyou kudasai.",
                "chinese": "7 歲以上的小朋友，請分別使用男湯與女湯喔。"
            }
        ]
    },
    {
        "id": "onsen_05",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "分かりました、気をつけます。",
                "tts_text": "分かりました、気をつけます。",
                "japanese_ruby": "<ruby>分<rt>わ</rt></ruby>かりました、<ruby>気<rt>き</rt></ruby>をつけます。",
                "romaji": "Wakarimashita, ki o tsukemasu.",
                "chinese": "我明白了，我們會注意的。"
            },
            {
                "japanese_raw": "タオルはお部屋から持って行ったほうがいいですか。",
                "tts_text": "タオルはお部屋から持って行ったほうがいいですか。",
                "japanese_ruby": "タオルはお<ruby>部屋<rt>へや</rt></ruby>から<ruby>持<rt>も</rt></ruby>って<ruby>行<rt>い</rt></ruby>ったほうがいいですか。",
                "romaji": "Taoru wa oheya kara motte itta hou ga ii desu ka.",
                "chinese": "毛巾需要從房間帶過去比較好嗎？"
            }
        ]
    },
    {
        "id": "onsen_06",
        "category": "星野溫泉用餐",
        "dialogue_id": "hoshino_onsen",
        "scenario": "星野溫泉用餐：蘋果廚房晚餐預約 ＋ 親子雪景泡湯規定",
        "speaker": "B (櫃檯)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "いえ、大浴場に新しいタオルをたくさん置いていますので、手ぶらで大丈夫ですよ。",
                "tts_text": "いえ、大浴場に新しいタオルをたくさん置いていますので、手ぶらで大丈夫ですよ。",
                "japanese_ruby": "いえ、<ruby>大浴場<rt>だいよくじょう</rt></ruby>に<ruby>新<rt>あたら</rt></ruby>しいタオルをたくさん<ruby>置<rt>お</rt></ruby>いていますので、<ruby>手<rt>て</rt></ruby>ぶらで<ruby>大丈夫<rt>だいじょうぶ</rt></ruby>ですよ。",
                "romaji": "Ie, daiyokujou ni atarashii taoru o takusan oite imasu node, tebura de daijoubu desu yo.",
                "chinese": "不用喔，大浴場放了很多乾淨的新毛巾，兩手空空過去就可以了。"
            },
            {
                "japanese_raw": "雪景色をゆっくり楽しんでくださいね。",
                "tts_text": "雪景色をゆっくり楽しんでくださいね。",
                "japanese_ruby": "<ruby>雪景色<rt>ゆきげしき</rt></ruby>をゆっくり<ruby>楽<rt>たの</rt></ruby>しんでくださいね。",
                "romaji": "Yukigeshiki o yukkuri tanoshinde kudasai ne.",
                "chinese": "請好好享受雪景溫泉喔。"
            }
        ]
    },

    # =====================================================
    # UNIT 15: 青森古川市場「のっけ丼」
    # =====================================================
    {
        "id": "market_01",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "すみません、のっけ丼の食事券を買いたいです。",
                "tts_text": "すみません、のっけ丼の食事券を買いたいです。",
                "japanese_ruby": "すみません、のっけ<ruby>丼<rt>どん</rt></ruby>の<ruby>食事券<rt>しょくじけん</rt></ruby>を<ruby>買<rt>か</rt></ruby>いたいです。",
                "romaji": "Sumimasen, nokkedon no shokujiken o kaitai desu.",
                "chinese": "不好意思，我想買自助海鮮丼（Nokkedon）的餐券。"
            },
            {
                "japanese_raw": "2,000円のチケットを3セットお願いします。",
                "tts_text": "2,000円のチケットを3セットお願いします。",
                "japanese_ruby": "2,000<ruby>円<rt>えん</rt></ruby>のチケットを3セットお<ruby>願<rt>ねが</rt></ruby>いします。",
                "romaji": "Nisen'en no chiketto o sansetto onegai shimasu.",
                "chinese": "請給我 3 組 2,000 日圓的餐券。"
            }
        ]
    },
    {
        "id": "market_02",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、ありがとうございます。",
                "tts_text": "はい、ありがとうございます。",
                "japanese_ruby": "はい、ありがとうございます。",
                "romaji": "Hai, arigatou gozaimasu.",
                "chinese": "好的，謝謝您。"
            },
            {
                "japanese_raw": "まず青い看板のお店で、チケット1枚とご飯を交換してくださいね。",
                "tts_text": "まず青い看板のお店で、チケット1枚とご飯を交換してくださいね。",
                "japanese_ruby": "まず<ruby>青<rt>あお</rt></ruby>い<ruby>看板<rt>かんばん</rt></ruby>のお<ruby>店<rt>みせ</rt></ruby>で、チケット1<ruby>枚<rt>まい</rt></ruby>とご<ruby>飯<rt>はん</rt></ruby>を<ruby>交換<rt>こうかん</rt></ruby>してくださいね。",
                "romaji": "Mazu aoi kanban no omise de, chiketto ichimai to gohan o koukan shite kudasai ne.",
                "chinese": "請先去藍色招牌的店家，用 1 張券換白飯喔。"
            }
        ]
    },
    {
        "id": "market_03",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "すみません、普通サイズのご飯を2つと、大盛りを1つください。",
                "tts_text": "すみません、普通サイズのご飯を2つと、大盛りを1つください。",
                "japanese_ruby": "すみません、<ruby>普通<rt>ふつう</rt></ruby>サイズのご<ruby>飯<rt>はん</rt></ruby>を2つと、<ruby>大盛<rt>おおも</rt></ruby>りを1つください。",
                "romaji": "Sumimasen, futsuu saizu no gohan o futatsu to, oomori o hitotsu kudasai.",
                "chinese": "不好意思，請給我 2 碗普通份量的白飯和 1 碗大碗的。"
            },
            {
                "japanese_raw": "あと、お味噌汁も2つお願いします。",
                "tts_text": "あと、お味噌汁も2つお願いします。",
                "japanese_ruby": "あと、お<ruby>味噌汁<rt>みそしる</rt></ruby>も2つお<ruby>願<rt>ねが</rt></ruby>いします。",
                "romaji": "Ato, omisoshiru mo futatsu onegai shimasu.",
                "chinese": "另外也請給我 2 碗味噌湯。"
            }
        ]
    },
    {
        "id": "market_04",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、普通盛りが1枚ずつ、大盛りは2枚になります。",
                "tts_text": "はい、普通盛りが1枚ずつ、大盛りは2枚になります。",
                "japanese_ruby": "はい、<ruby>普通盛<rt>ふつうも</rt></ruby>りが1<ruby>枚<rt>まい</rt></ruby>ずつ、<ruby>大盛<rt>おおも</rt></ruby>りは2<ruby>枚<rt>まい</rt></ruby>になります。",
                "romaji": "Hai, futsuumori ga ichimai zutsu, oomori wa nimai ni narimasu.",
                "chinese": "好的，普通碗各 1 張券，大碗需要 2 張券喔。"
            },
            {
                "japanese_raw": "お味噌汁は1つ1枚です。",
                "tts_text": "お味噌汁は1つ1枚です。",
                "japanese_ruby": "お<ruby>味噌汁<rt>みそしる</rt></ruby>は1つ1<ruby>枚<rt>まい</rt></ruby>です。",
                "romaji": "Omisoshiru wa hitotsu ichimai desu.",
                "chinese": "味噌湯每碗是 1 張券。"
            }
        ]
    },
    {
        "id": "market_05",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "A (旅客)",
        "speaker_role": "user",
        "sub_sentences": [
            {
                "japanese_raw": "ホタテとイクラを1つずつ乗せてください。",
                "tts_text": "ホタテとイクラを1つずつ乗せてください。",
                "japanese_ruby": "ホタテとイクラを1つずつ<ruby>乗<rt>の</rt></ruby>せてください。",
                "romaji": "Hotate to ikura o hitotsu zutsu nosete kudasai.",
                "chinese": "請幫我放干貝和鮭魚卵各一份。"
            },
            {
                "japanese_raw": "子供は生ものが食べられないので、卵焼きと焼き魚もいただけますか。",
                "tts_text": "子供は生ものが食べられないので、卵焼きと焼き魚もいただけますか。",
                "japanese_ruby": "<ruby>子供<rt>こども</rt></ruby>は<ruby>生<rt>なま</rt></ruby>ものが<ruby>食<rt>た</rt></ruby>べられないので、<ruby>卵焼<rt>たまごや</rt></ruby>きと<ruby>焼<rt>や</rt></ruby>き<ruby>魚<rt>ざかな</rt></ruby>もいただけますか。",
                "romaji": "Kodomo wa namamono ga taberarenai node, tamagoyaki to yakizakana mo itadakemasu ka.",
                "chinese": "小朋友不敢吃生食，請問也可以給我玉子燒和烤魚嗎？"
            }
        ]
    },
    {
        "id": "market_06",
        "category": "古川市場",
        "dialogue_id": "furukawa_market",
        "scenario": "青森古川市場：のっけ丼買餐券 ＋ 親子點海鮮與熟食",
        "speaker": "B (店員)",
        "speaker_role": "staff",
        "sub_sentences": [
            {
                "japanese_raw": "はい、どうぞ！全部でチケット4枚になります。",
                "tts_text": "はい、どうぞ！全部でチケット4枚になります。",
                "japanese_ruby": "はい、どうぞ！<ruby>全部<rt>ぜんぶ</rt></ruby>でチケット4<ruby>枚<rt>まい</rt></ruby>になります。",
                "romaji": "Hai, douzo! Zenbu de chiketto yonmai ni narimasu.",
                "chinese": "好的，給您！總共是 4 張餐券喔。"
            },
            {
                "japanese_raw": "あちらの休憩スペースに座って、ゆっくり召し上がってくださいね。",
                "tts_text": "あちらの休憩スペースに座って、ゆっくり召し上がってくださいね。",
                "japanese_ruby": "あちらの<ruby>休憩<rt>きゅうけい</rt></ruby>スペースに<ruby>座<rt>すわ</rt></ruby>って、ゆっくり<ruby>召<rt>め</rt></ruby>し<ruby>上<rt>あ</rt></ruby>がってくださいね。",
                "romaji": "Achira no kyuukei supeesu ni suwatte, yukkuri meshiagatte kudasai ne.",
                "chinese": "請到那邊的休息區坐下來慢慢享用喔。"
            }
        ]
    }
]


def expand_turn(t):
    sid = t["id"]
    subs = []
    for idx, sub in enumerate(t["sub_sentences"]):
        sub_id = f"{sid}_s{idx+1}"
        subs.append({
            "sub_id": sub_id,
            "audio_id": sid if len(t["sub_sentences"]) == 1 else sub_id,
            "japanese_raw": sub["japanese_raw"],
            "tts_text": sub["tts_text"],
            "japanese_ruby": sub["japanese_ruby"],
            "romaji": sub["romaji"],
            "chinese": sub["chinese"],
        })
    return {
        "id": sid,
        "category": t["category"],
        "dialogue_id": t["dialogue_id"],
        "scenario": t["scenario"],
        "speaker": t["speaker"],
        "speaker_role": t["speaker_role"],
        "japanese_raw": "".join(s["japanese_raw"] for s in subs),
        "tts_text": "".join(s["tts_text"] for s in subs),
        "japanese_ruby": "".join(s["japanese_ruby"] for s in subs),
        "romaji": " ".join(s["romaji"] for s in subs),
        "chinese": "".join(s["chinese"] for s in subs),
        "sub_sentences": subs,
    }


async def gen_tts(audio_id, tts_text, role, audio_dir, sem):
    async with sem:
        voice = "ja-JP-KeitaNeural" if role == "user" else "ja-JP-NanamiNeural"
        clean_tts = tts_text.lstrip("….").strip()
        created = []
        for suf, rate, label in [("", "+0%", "Normal"), ("_slow", "-25%", "Slow")]:
            out_path = os.path.join(audio_dir, f"{audio_id}{suf}.mp3")
            for attempt in range(3):
                try:
                    comm = edge_tts.Communicate(text=clean_tts, voice=voice, rate=rate)
                    await comm.save(out_path)
                    if os.path.getsize(out_path) > 500:
                        created.append((out_path, role))
                        print(f"[{audio_id}{suf}] Generated {label}")
                        break
                except Exception as e:
                    print(f"[{audio_id}{suf}] Error attempt {attempt+1}: {e}")
                    await asyncio.sleep(1.5)
        return created


def calibrate_mp3(args):
    path, role = args
    gain_db = MALE_GAIN_DB if role == "user" else FEMALE_GAIN_DB
    tmp_path = path + ".tmp.mp3"
    af = f"volume={gain_db:+.2f}dB,alimiter=limit=-1dB:level=false:attack=5:release=50"
    p = subprocess.run(
        [
            FFMPEG, "-y", "-i", path,
            "-af", af,
            "-c:a", "libmp3lame", "-b:a", "48k", "-ar", "24000", "-ac", "1",
            tmp_path
        ],
        capture_output=True, text=True
    )
    if p.returncode != 0 or not os.path.exists(tmp_path) or os.path.getsize(tmp_path) < 500:
        raise RuntimeError(f"FFmpeg failed on {path}: {p.stderr[-300:]}")
    os.replace(tmp_path, path)
    # Measure resulting LUFS
    m = subprocess.run(
        [FFMPEG, "-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True
    )
    lufs = re.findall(r"I:\s+(-?\d+\.\d+)\s+LUFS", m.stderr)
    return (path, role, float(lufs[-1]) if lufs else None)


async def main():
    json_path = "sentences.json"
    audio_dir = "audio"
    os.makedirs(audio_dir, exist_ok=True)

    with open(json_path, "r", encoding="utf-8") as f:
        existing = json.load(f)

    expanded = [expand_turn(t) for t in NEW_TURNS]
    new_ids = {t["id"] for t in expanded}
    merged = [x for x in existing if x["id"] not in new_ids] + expanded

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    print(f"Updated sentences.json: {len(merged)} total turns ({len(expanded)} new turns).")

    # Collect TTS jobs (full turn + sub-sentences)
    tts_jobs = []
    for item in expanded:
        role = item["speaker_role"]
        tts_jobs.append((item["id"], item["tts_text"], role))
        for sub in item["sub_sentences"]:
            if sub["audio_id"] != item["id"]:
                tts_jobs.append((sub["audio_id"], sub["tts_text"], role))

    print(f"Generating {len(tts_jobs)*2} MP3 files with Edge-TTS...")
    sem = asyncio.Semaphore(8)
    nested = await asyncio.gather(*(gen_tts(aid, tts, role, audio_dir, sem) for aid, tts, role in tts_jobs))
    all_files = [pair for group in nested for pair in group]

    print(f"\nCalibrating loudness for {len(all_files)} new MP3 files (Male {MALE_GAIN_DB:+.2f} dB, Female {FEMALE_GAIN_DB:+.2f} dB)...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        stats = list(ex.map(calibrate_mp3, all_files))

    m_vals = [x[2] for x in stats if x[1] == "user" and x[2] is not None]
    f_vals = [x[2] for x in stats if x[1] == "staff" and x[2] is not None]
    m_avg = sum(m_vals) / len(m_vals)
    f_avg = sum(f_vals) / len(f_vals)
    print(f"New files calibrated! Male avg={m_avg:.2f} LUFS (n={len(m_vals)}), Female avg={f_avg:.2f} LUFS (n={len(f_vals)}), Delta={f_avg-m_avg:+.2f} LUFS")


if __name__ == "__main__":
    asyncio.run(main())
