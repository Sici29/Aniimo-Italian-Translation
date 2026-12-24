# Verifica installer 1.0.4238634.0

- Client `4238634`, Steam `27627957`, revisione Lua `21851a71fd21c98c6892a9d242eaeea9`, archive SHA-256 `859c0e5289919cef30e47553edf34a4d087c6aa9d71f33eb5637bb53f15987a6`.
- Differenziale rispetto a `4192295` (`159.596` → `160.672` chiavi): 1.195 chiavi aggiunte, 3.349 modificate (di cui 2.407 solo per caratteri invisibili `\u2060`/`\u200b`), 119 rimosse. Tutte le 4.544 chiavi interessate risultano verificate e allineate.
- Font nativi: verificati con `UnityPy` i nuovi pacchetti (`xpt21_ar_xgui_3f711bf8_ui_font_8d5437b3_ass_0_3650175a3036a8cbba9ec6b27edfae30.uab` e `ar_xgui_xgui_font_8d5437b3_ass_0_8febd0bc0e12f463e542a802d21961ac.uab`); confermata la presenza di tutte le 12 vocali accentate italiane (`àèéìòùÀÈÉÌÒÙ`) in `UI_Font_Chinese_Other` (fallback di `UI_Font_Chinese`) e `UI_Font_Europe`. Nessun file font modificato.
- Catalogo e manifest incorporati verificati (`0` tag mancanti o errati su `160.672` chiavi). Installazione e controllo eseguiti sull'installazione Steam reale: `160.672/160.672` tradotte, `0` fallback, `Strutture tecniche: compatibili`.
- Test del repository: `163` riusciti e `42` saltati (`OK`). Resa in gioco non verificata.
- SHA-256 catalogo (`data/translation_it.csv`): `ff56e77d24bb36f3627ce5fc1f0987055d71856ce126c65285ea919cea93a92d`
- SHA-256 EXE (`dist/Aniimo-Italian-Translation.exe`): `61f902e33a90fb96ca931f3c414554185307faefecece7363a614d85c687b6b6`
