# Кандидатные участники shared-state модуля reset/startup

Срез на 2026-11-02 из `_generated/source-ram-owner-audit.json` для pinned
reference BIN. В 69 reset/interrupt cross-root storage cells найдено 118
различных функций-читателей или писателей. Это точный набор участников
кандидатов, не 118 доказанных гонок и не утверждение, что каждая функция
самостоятельно имеет незакрытый контракт. Связи function↔cell↔root и исходные
ссылки остаются в `../_generated/source-ram-owner-audit.md`; индивидуальный
per-cell closure status ещё предстоит проставить.

Адреса storage cells: `0x00`, `0x10`–`0x17`, `0x20`–`0x2D`, `0x2F`,
`0x38`, `0x39`, `0x3C`–`0x3F`, `0x44`–`0x4A`, `0x4C`–`0x52`,
`0x54`, `0x55`, `0x57`–`0x59`, `0x5C`, `0x5D`, `0x5F`, `0x61`,
`0x64`–`0x69`, `0x6F`, `0x71`–`0x72`, `0x78`–`0x7E`.

## CFG-функции-участники

`MOD00_FN00DB`, `MOD00_FN0105`, `MOD00_FN061D`, `MOD00_FN08F1`,
`MOD00_FN4666`, `MOD00_FN4882`, `MOD00_FN49D1`, `MOD00_FN49DC`,
`MOD00_FN4A6C`, `MOD00_FNA5B6`, `MOD00_FNA817`, `MOD00_FNAAC9`,
`MOD00_FNAC11`, `MOD00_FNAC7E`, `MOD00_FNAD09`, `MOD00_FNADAB`,
`MOD00_FNAE83`, `MOD00_FNAEA0`, `MOD00_FNAEB4`, `MOD00_FNB1A4`,
`MOD00_FNB1CF`, `MOD00_FNB284`, `MOD00_FNB2CB`, `MOD00_FNB497`,
`MOD00_FNB4C6`, `MOD00_FNB4F6`, `MOD00_FNB516`, `MOD00_FNB63A`,
`MOD00_FNB6F4`, `MOD00_FNB765`, `MOD00_FNB7ED`, `MOD00_FNB862`,
`MOD00_FNB940`, `MOD00_FNB993`, `MOD00_FNB9A7`, `MOD00_FNBFD6`,
`MOD00_FNBFFA`, `MOD00_FNC008`, `MOD00_FNC019`, `MOD00_FNC049`,
`MOD00_FNC069`, `MOD00_FNC07E`, `MOD00_FNC097`, `MOD00_FNC0C2`,
`MOD00_FNCB05`, `MOD00_FNCBBC`, `MOD00_FNCBFE`, `MOD00_FNCC26`,
`MOD00_FNCC75`, `MOD00_FNCD10`, `MOD00_FNCD27`, `MOD00_FNCD4B`,
`MOD00_FNCDA1`, `MOD00_FNCDC9`, `MOD00_FNCDE8`, `MOD00_FNCE33`,
`MOD00_FNCE75`, `MOD00_FNCE8C`, `MOD00_FNCEFB`, `MOD00_FNCFC4`,
`MOD00_FNCFEF`, `MOD00_FND01D`, `MOD00_FND04E`, `MOD00_FND11A`,
`MOD00_FND1E1`, `MOD00_FND1FB`, `MOD00_FND20C`, `MOD00_FND251`,
`MOD00_FND28B`, `MOD00_FND2D6`, `MOD00_FND321`, `MOD00_FND365`,
`MOD00_FND3A2`, `MOD00_FND3CD`, `MOD00_FND3F8`, `MOD00_FND423`,
`MOD00_FND44E`, `MOD00_FND49E`, `MOD00_FND5C6`, `MOD00_FND61E`,
`MOD00_FND676`, `MOD00_FND6B9`, `MOD00_FND6FC`, `MOD00_FND73B`,
`MOD00_FND77E`, `MOD00_FND7C5`, `MOD00_FND7F8`, `MOD00_FND82D`,
`MOD00_FND881`, `MOD00_FND8E0`, `MOD00_FND967`, `MOD00_FNDA2D`,
`MOD00_FNDA50`, `MOD00_FNDB5F`, `MOD00_FNDB94`, `MOD00_FNDBC1`,
`MOD00_FNDBEE`, `MOD00_FNDC20`, `MOD00_FNDC52`, `MOD00_FNDC7F`,
`MOD00_FNDCAC`, `MOD00_FNDCD7`, `MOD00_FNDDF4`, `MOD00_FNDE49`,
`MOD00_FNDE58`, `MOD00_FNDE9E`, `MOD00_FNDEFC`, `MOD00_FNDF24`,
`MOD00_FNDFC9`, `MOD00_FNE02F`, `MOD00_FNE156`, `MOD00_FNE164`,
`MOD00_FNE2A5`, `MOD00_FNE49B`, `MOD00_FNE57B`, `MOD00_FNE5B9`,
`MOD00_FNE7C5`, `MOD00_FNE815`.

## Критерий закрытия модуля

Для каждой из 69 storage groups нужно отметить resolved/unresolved и приложить
инициализацию, полные writer/reader sites, lifetime, precedence и возможные
межконтекстные interleavings по source→CFG→listing→reference BIN. Выборка
только статических owner IDs не доказывает гонку или естественную достижимость;
последняя учитывается отдельно в Tier-B `OQ-RESET-018`.
