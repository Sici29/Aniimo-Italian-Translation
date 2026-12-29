# Verifica installer 1.0.4263658.0

- Client `4263658`, Steam `27750365`, revisione Lua `9570c29e8b0926a7e4a9cf8365b2f413`, archive SHA-256 `ecb45b8cea8e7c37ed7ba8aa32ca6bb5d65e0207511c1f4d80e214f74ba6c178`.
- Differenziale rispetto a `4238634` (`160.672` → `160.678` chiavi): 6 chiavi aggiunte, 112 modificate, 0 rimosse. Tutte le 118 chiavi interessate (`93` testi unici) risultano verificate e allineate.
- Font nativi: verificati con `UnityPy` i nuovi pacchetti (`xpt21_ar_xgui_3f711bf8_ui_font_8d5437b3_ass_0_ffa3183b1126c1eb8bbc3907990f58f9.uab` e `ar_xgui_xgui_font_8d5437b3_ass_0_f1178e7f8da223957c660b8cf59d654c.uab`); confermata la presenza di tutte le 12 vocali accentate italiane (`àèéìòùÀÈÉÌÒÙ`) in `UI_Font_Chinese_Other` (fallback di `UI_Font_Chinese`) e `UI_Font_Europe`. Nessun file font modificato.
- Catalogo e manifest incorporati verificati (`0` tag mancanti o errati su `160.678` chiavi). Installazione e controllo eseguiti sull'installazione Steam reale: `160.678/160.678` tradotte, `0` fallback, `Strutture tecniche: compatibili`.
- Test del repository: `163` riusciti e `42` saltati (`OK`). Resa in gioco non verificata.
- SHA-256 catalogo (`data/translation_it.csv`): `acc13628c0c97f1f13773376fdbd7f3e6be6d541c51ca8225927f004a8574417`
- SHA-256 EXE (`dist/Aniimo-Italian-Translation.exe`): `21006d0ef79013652a67648346655ab28e942494c498fa70956f6b72e8a9a2cf`
