// Part 34.3: the list toolbar (Views / Columns / Export) on every list page was English-only - the Hindi / Tamil
// click crawl listed "Views, Columns, Export" on 38 pages.
export const en = {
  "list.views": "Views",
  "list.no_views": "No saved views yet",
  "list.default": "(default)",
  "list.shared": "shared",
  "list.save_as": "Save current as…",
  "list.view_name": "New view name",
  "list.save": "Save",
  "list.columns": "Columns",
  "list.export": "Export",
  "list.bulk": "Bulk actions",
  "list.selected": "{count} selected",
};

export const hi: Partial<Record<keyof typeof en, string>> = {
  "list.views": "सहेजे गए व्यू",
  "list.no_views": "अभी कोई सहेजा गया व्यू नहीं",
  "list.default": "(डिफ़ॉल्ट)",
  "list.shared": "साझा",
  "list.save_as": "अभी की सूची इस नाम से सहेजें…",
  "list.view_name": "नए व्यू का नाम",
  "list.save": "सहेजें",
  "list.columns": "कॉलम",
  "list.export": "डाउनलोड करें",
  "list.bulk": "एक साथ कई पर काम",
  "list.selected": "{count} चुने गए",
};

export const ta: Partial<Record<keyof typeof en, string>> = {
  "list.views": "சேமித்த காட்சிகள்",
  "list.no_views": "இன்னும் சேமித்த காட்சி இல்லை",
  "list.default": "(இயல்பு)",
  "list.shared": "பகிரப்பட்டது",
  "list.save_as": "இப்போதைய பட்டியலை இப்பெயரில் சேமி…",
  "list.view_name": "புதிய காட்சியின் பெயர்",
  "list.save": "சேமி",
  "list.columns": "நெடுவரிசைகள்",
  "list.export": "பதிவிறக்கு",
  "list.bulk": "ஒரே நேரத்தில் பலவற்றுக்கு",
  "list.selected": "{count} தேர்ந்தெடுக்கப்பட்டன",
};
