# -*- coding: utf-8 -*-
import pandas as pd
import random

def generuj_towary(seed=42):
    """
    Generuje początkową listę 7 przykładowych towarów dla magazynu elektroniki.
    Używa dedykowanego generatora random.Random z ziarnem (seed), aby zapewnić powtarzalność.
    """
    rng = random.Random(seed)
    produkty = [
        "Smartfon XYZ", 
        "Laptop Ultrabook", 
        "Słuchawki Bezprzewodowe", 
        "Ładowarka USB-C", 
        "Powerbank 20000mAh", 
        "Mysz Bezprzewodowa", 
        "Monitor 24 cale"
    ]
    
    # Losujemy początkowe ilości z zakresu 5 do 30
    dane = []
    for prod in produkty:
        ilosc = rng.randint(5, 30)
        dane.append({"nazwa": prod, "liczba": ilosc})
        
    return pd.DataFrame(dane)

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar do magazynu. Zwraca nowy DataFrame.
    Jeśli towar już istnieje, zwiększa jego ilość.
    Jeśli nie istnieje, dopisuje go na koniec.
    """
    # Pracujemy na kopii ramki danych
    df_copy = df.copy()
    nazwa_strip = nazwa.strip()
    
    # Szukamy czy towar już istnieje w kolumnie 'nazwa' (ignorując wielkość liter)
    maska = df_copy['nazwa'].str.lower() == nazwa_strip.lower()
    
    if maska.any():
        # Aktualizujemy istniejący towar
        idx = df_copy[maska].index[0]
        df_copy.loc[idx, 'liczba'] += n
    else:
        # Tworzymy nowy wiersz i dołączamy za pomocą pd.concat
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_strip, "liczba": n}])
        df_copy = pd.concat([df_copy, nowy_wiersz], ignore_index=True)
        
    return df_copy

def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Zwraca nowy DataFrame.
    Zgłasza ValueError, jeśli towaru nie ma lub jego stan jest niewystarczający.
    """
    df_copy = df.copy()
    nazwa_strip = nazwa.strip()
    
    maska = df_copy['nazwa'].str.lower() == nazwa_strip.lower()
    
    if not maska.any():
        raise ValueError(f"Błąd: Towaru '{nazwa_strip}' nie ma w magazynie.")
        
    idx = df_copy[maska].index[0]
    obecny_stan = df_copy.loc[idx, 'liczba']
    
    if obecny_stan < n:
        raise ValueError(f"Błąd: Niewystarczająca ilość towaru '{df_copy.loc[idx, 'nazwa']}'. Dostępne: {obecny_stan}, żądane: {n}.")
        
    # Odejmujemy stan (jeśli wyjdzie 0, towar nadal zostaje w tabeli)
    df_copy.loc[idx, 'liczba'] = obecny_stan - n
    return df_copy
