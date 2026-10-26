/* skill: doxygen · danaco-id-0696 · program: doxygen · plik: assets/konto.h
 * Nagłówek z celowymi brakami dokumentacji: brak \param na, zły \param idd, funkcja bez opisu. */
/** \file konto.h
 *  \brief Operacje na kontach.
 */

/** \brief Przelewa kwotę między kontami.
 *  \param z identyfikator konta źródłowego
 *  \param kwota kwota w groszach, większa od zera
 */
int przelew(int z, int na, long kwota);

/** \brief Zamyka konto.
 *  \param idd identyfikator konta
 */
void zamknij(int id);

int nieopisana(int x);
/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. */
