# Pylint-raportti

Pylint on ajettu seuraavalle tiedostolle

```
pylint app.py db.py forum.py seed.py users.py
```

koska `config.py` ei laitettu repositorioon.

Pylint antaa seuraava raportti:
```
************* Module app
app.py:14:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:18:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:22:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:40:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:47:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:62:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:81:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:90:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:127:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:159:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:177:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:197:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:217:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:234:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:234:0: R0911: Too many return statements (7/6) (too-many-return-statements)
app.py:267:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:288:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:294:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:304:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:322:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module db
db.py:5:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:12:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:21:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:24:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module forum
forum.py:5:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:12:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:20:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:42:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:42:0: R0913: Too many arguments (6/5) (too-many-arguments)
forum.py:42:0: R0917: Too many positional arguments (6/5) (too-many-positional-arguments)
forum.py:52:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:60:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:66:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:75:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:84:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:89:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:93:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:96:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:113:0: C0116: Missing function or method docstring (missing-function-docstring)
forum.py:132:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module seed
seed.py:20:0: C0301: Line too long (108/100) (line-too-long)
seed.py:28:0: C0116: Missing function or method docstring (missing-function-docstring)
seed.py:39:0: C0116: Missing function or method docstring (missing-function-docstring)
seed.py:44:0: C0116: Missing function or method docstring (missing-function-docstring)
seed.py:51:0: C0116: Missing function or method docstring (missing-function-docstring)
seed.py:58:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module users
users.py:5:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:20:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:25:0: C0116: Missing function or method docstring (missing-function-docstring)
users.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)

------------------------------------------------------------------
Your code has been rated at 8.64/10 (previous run: 8.64/10, +0.00)
```

## C0116: Missing function or method docstring (missing-function-docstring)
Jokaisessa moduulissa on lyhyt docstring paitsi funktioilla ei ole. Funktiot ovat lyhyitä ja niiden nimet selkeästi kertovat, mitä ne tekee.

## R0911: Too many return statements (7/6) (too-many-return-statements)
Ilmoitus koskee funktiota register, joka käsittelee tunnuksen luomisen. Funktiossa on yksi return-lause jokaista tilannetta varten: jo kirjautuneen käyttäjän ohjaus etusivulle, lomakkeen näyttäminen, virheellinen tunnus ja salasana, salasanat eivät ole samaa, tunnus on jo varattu sekä onnistunut tunnuksen luominen. Jokaisessa virhetilanteessa käyttäjälle näytetään oma virheilmoitus.

Raja ylittyy vain yhdellä, ja return-lauseet vastaavat suoraan eri tilanteita, jotka on käsitelty peräkkäin ylhäältä alas. Päätelin että funktion pilkkominen pienempiin osiin ei tekisi koodista selkeämpää.

## R0913: Too many arguments (6/5) (too-many-arguments)
Kaikki kuusi tietoa tarvitaan reitin lisäämiseen. Argumenttien määrä ylittää pylintin rajan vain yhdellä. Argumenttien kokoaminen esimerkiksi yhdeksi sanakirjaksi ei tekisi funktiokutsusta selkeämpää, koska tiedot pitäisi silloin ensin koota ja sitten purkaa uudelleen funktiossa.
