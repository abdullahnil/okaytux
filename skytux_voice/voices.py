"""The languages of Claude Code's dictation, each with a Piper voice: where it is, its size and its checksums.
The Japanese voice would need more software, so there are no spoken replies in Japanese."""
from typing import NamedTuple

ADDRESS = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


class Voice(NamedTuple):
    language: str
    name: str
    folder: str
    size: int
    model: str  # SHA-256
    settings: str  # SHA-256
    licence: str


LANGUAGES = {
    "id": "Bahasa Indonesia",
    "da": "Dansk",
    "de": "Deutsch",
    "en": "English",
    "es": "Español",
    "fr": "Français",
    "it": "Italiano",
    "nl": "Nederlands",
    "no": "Norsk",
    "pl": "Polski",
    "pt": "Português",
    "sv": "Svenska",
    "tr": "Türkçe",
    "cs": "Čeština",
    "el": "Ελληνικά",
    "ru": "Русский",
    "uk": "Українська",
    "hi": "हिन्दी",
    "ja": "日本語",
    "ko": "한국어",
}

VOICES = {voice.language: voice for voice in (
    Voice("cs", "cs_CZ-jirka-medium", "cs/cs_CZ/jirka/medium", 63221984,
          "9bc0b76bb8f26e1d542bf7ed2ce8a6c764605a5f6edcc7663bd637d0b684c5d9",
          "0f3e02a631b1c17b4d6bb2fda7f113d5d52788c6494884f4e376b4b6f50cea1e", "CC0"),
    Voice("da", "da_DK-talesyntese-medium", "da/da_DK/talesyntese/medium", 63201294,
          "b9271efd25f7b8494bbd28d48dd675c8c119daa284f3ee488008935f515f1241",
          "89fe13bd251406cc0088570d103ea7ac35823211d8466faf913268ab8506f41b", "CC0"),
    Voice("nl", "nl_NL-pim-medium", "nl/nl_NL/pim/medium", 63221984,
          "1e1ed370c3b60ca734e525bdcd1f05f71b42bfb0a15693f1e89c012d72052d2a",
          "eaf09475a6b62191e2f3045202d63b9eb77d5f9769cf2de2f12d4d3c046bf3ac", "CC0"),
    Voice("en", "en_US-ljspeech-medium", "en/en_US/ljspeech/medium", 63531379,
          "6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22",
          "141d612cc0a95ed7efc1ca936b845c2364967f2e9217c5dbfcf69fc4d6c65860", "Public domain"),
    Voice("fr", "fr_FR-siwis-medium", "fr/fr_FR/siwis/medium", 63221984,
          "b1d946fd68d0347155fa59bce0a018924abbef3c1561181db45ca463d83963ef",
          "3b3efdbcdcae930c40d8255527170ec5c87bf05e510b67f53d75fd028df40f43", "CC BY 4.0"),
    Voice("de", "de_DE-thorsten-medium", "de/de_DE/thorsten/medium", 63221984,
          "fd270eb3d1ebf91d763f8a0f949b1b1bebdfefaea18c3aaf8577dd34536e064f",
          "e5bb7410dcbbcc0be6f4544f6bc66612b315ab5cb3099ec44bb46d860bc7cca9", "CC0"),
    Voice("el", "el_GR-rapunzelina-medium", "el/el_GR/rapunzelina/medium", 63221984,
          "02d4d1ad78f26f6931672536b77034efdc55dbc827ce3cdbedec14fbf8d0288d",
          "b612d17c62dd01b48ccfa9b0b11ab147ec50eb3802dd4f76e6a6838900b018c1", "CC0"),
    Voice("hi", "hi_IN-pratham-medium", "hi/hi_IN/pratham/medium", 63516050,
          "169964b0871667f6793416d4b35e97357a68ba1ad01df8580c28048989ee7693",
          "b68edd2cd7950dd436314013b7cd12e9699e5a3f6fe5af5af94294cf6aa7b9fd", "CC BY-NC-SA 4.0"),
    Voice("id", "id_ID-news_tts-medium", "id/id_ID/news_tts/medium", 63221984,
          "8c57c071ceef15308b56d7a6860b096d4c85d18195ad62fb118bfa7e7e48163f",
          "aaf5db003f2cfcd478340b52abe7cdea2f68dbdfe503c677f03470fa4f90b8fd", "CC BY-NC-SA 4.0"),
    Voice("it", "it_IT-paola-medium", "it/it_IT/paola/medium", 63221984,
          "f9b8658aa8c01f8280aa88488f6e7643a639b6225a81514c40440a01f6364a20",
          "10e46e8534dd2d4051f1534ba6542f189f854454acea44a6d45ff464a83260fa", "CC0"),
    Voice("ko", "ko_KR-kss-medium", "ko/ko_KR/kss/medium", 63221984,
          "4c734a734ae97d708ef94f147ad920d92b625a8a195b2c045ab3064c29ee0281",
          "e48e17b31111ab49e1f2f22cd93954fb0cfdd22a5df338673ef776fd4d4d6508", "CC BY-NC-SA 4.0"),
    Voice("no", "no_NO-talesyntese-medium", "no/no_NO/talesyntese/medium", 63221984,
          "f5f33d4e2a67cbef7cc5bab6d4b773a815e6a5cb02438509ea9b7493696f539f",
          "373bcab7364e99f8ab9d4ffc79dfb7599171000e62c010d4354a3268bd2d404c", "CC0"),
    Voice("pl", "pl_PL-gosia-medium", "pl/pl_PL/gosia/medium", 63221984,
          "d322ded1f1daffeab41bbacd43d6f62ac83a4a5d4d63a297aa39f345f506b358",
          "f0cc2f4f53d60274a79bf6ec9d8d17c02e188ae3c7cc170f6d308a97526c351b", "CC0"),
    Voice("pt", "pt_BR-faber-medium", "pt/pt_BR/faber/medium", 63221984,
          "75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc",
          "6b6801319e5a70aa4d75c63343515f55d1cd671ecd1ac511586bc16216812261", "CC0"),
    Voice("ru", "ru_RU-dmitri-medium", "ru/ru_RU/dmitri/medium", 63221984,
          "9ed9941bac7373f2ec1be36627e0e71a349a59ca5522d4363fd50701db05193a",
          "c3741c9c1558fc38e902fd80d39155c32a7d019d7d17e3a43eac66b7bd3fbe09", "CC0"),
    Voice("es", "es_ES-davefx-medium", "es/es_ES/davefx/medium", 63221984,
          "d2c9224e122321aac3c33343957fff4d0f465226cb74c66b0f520ca3f8c0dd07",
          "7d82d069eccca0f87963bd23c33166fe1ef6d24a6b231543931bfe692397f256", "CC0"),
    Voice("sv", "sv_SE-nst-medium", "sv/sv_SE/nst/medium", 63104526,
          "df011f56825a59dd1efc080c38a65a1ef70407e60f63050e9246f43a3d7e471e",
          "d45dd74cbb4eca58694bf04a97e243044092476f28a55ae26424f0653086980a", "CC0"),
    Voice("tr", "tr_TR-dfki-medium", "tr/tr_TR/dfki/medium", 63221984,
          "2a1eeca0c95bbd0b941544c78f2e70403c12498f6f19a6b61c3f95aa2fed8e25",
          "78a1d043af1f005527a76cccdde27bd628264db66069f179631288cfc7c92094", "CC BY-NC-SA 4.0"),
    Voice("uk", "uk_UA-lada-medium", "uk/uk_UA/lada/medium", 63221984,
          "12a880820fa1088643a46c8d483624ca7df7bdca945c3496f5f9fa4386c75317",
          "75fd595669f0777880f9a0d9d6548151ffe827e799fb67a069ce50af90a1993a", "Apache 2.0"),
)}
