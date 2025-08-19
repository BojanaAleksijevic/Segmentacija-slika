# Segmentacija Slika

Ovaj projekat je GUI aplikacija za **segmentaciju slika** korišćenjem različitih metoda pragovanja i detekcije ivica. Projekat je napravljen u **Python-u** koristeći **Tkinter** - za potrebe GUI-a, **OpenCV**, **NumPy**, i **PIL** (Pillow).

---

## Funkcionalnosti

Aplikacija omogućava primenu sledecih metoda na jednoj slici:

1. **Globalni prag** – klasicno pragovanje sa definisanim pragom.
2. **Otsu metoda** – automatsko odredjivanje optimalnog praga.
3. **Otsu + Smoothing** – Otsu pragovanje nakon blurovanja slike radi smanjenja šuma.
4. **Lokalni prag (adaptivni)** – prag koji se računa po blokovima piksela sa dodatnim pomakom (offset) C.
5. **Detekcija ivica** – Sobel operator za detekciju ivica.

Korisnik može menjati parametre u realnom vremenu pomoću klizaca:

- `Globalni prag` – vrednost od 0 do 255.
- `Block size (local)` – veličina bloka za adaptivni prag (neparan broj piksela).
- `C (local offset)` – pomak lokalnog praga (negativan ili pozitivan).

---
Startovanjem programa, otvara se prozor:

**Početni ekran:**  
![Početni ekran](screenshots/start_screen.png)

Klikom na dugme **Otvori sliku** se bira i upload-uje slika za obradu.

**Uvezena slika:**  
![Uvezena slika](screenshots/image_loaded.png)

Sada postoji mogucnost za podesavanje odredjenih pragova koji nisu fiksni. U pitanju je globalni prag i podesavanja bloka i C offseta za lokalni prag.