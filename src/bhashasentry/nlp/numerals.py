import re
from typing import Dict

class IndicNumeralStandardizer:
    """
    Standardizes native Indic numerals to Western Arabic numerals (0-9)
    to prevent numeral misinterpretation and date hallucinations.
    Supports Devanagari, Bengali, Gurmukhi, Gujarati, Odia, Tamil, Telugu, Kannada, Malayalam.
    """
    
    NUMERAL_MAPS: Dict[str, str] = {
        # Devanagari (Hindi, Marathi)
        '०': '0', '१': '1', '२': '2', '३': '3', '४': '4',
        '५': '5', '६': '6', '७': '7', '८': '8', '९': '9',
        # Bengali
        '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4',
        '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9',
        # Gurmukhi (Punjabi)
        '੦': '0', '੧': '1', '੨': '2', '੩': '3', '੪': '4',
        '੫': '5', '੬': '6', '੭': '7', '੮': '8', '੯': '9',
        # Gujarati
        '૦': '0', '૧': '1', '૨': '2', '૩': '3', '૪': '4',
        '૫': '5', '૬': '6', '૭': '7', '૮': '8', '૯': '9',
        # Odia
        '୦': '0', '୧': '1', '୨': '2', '୩': '3', '୪': '4',
        '୫': '5', '୬': '6', '୭': '7', '୮': '8', '୯': '9',
        # Telugu
        '౦': '0', '౧': '1', '౨': '2', '౩': '3', '౪': '4',
        '౫': '5', '౬': '6', '౭': '7', '౮': '8', '౯': '9',
        # Kannada
        '೦': '0', '೧': '1', '೨': '2', '೩': '3', '೪': '4',
        '೫': '5', '೬': '6', '೭': '7', '೮': '8', '೯': '9',
        # Malayalam
        '൦': '0', '൧': '1', '൨': '2', '൩': '3', '൪': '4',
        '൫': '5', '൬': '6', '൭': '7', '൮': '8', '൯': '9',
        # Tamil (traditional)
        '௧': '1', '௨': '2', '௩': '3', '௪': '4', '௫': '5',
        '௬': '6', '௭': '7', '௮': '8', '௯': '9', '௰': '10'
    }
    
    def normalize_numerals(self, text: str) -> str:
        if not text:
            return ""
        result = []
        for ch in text:
            result.append(self.NUMERAL_MAPS.get(ch, ch))
        return "".join(result)
