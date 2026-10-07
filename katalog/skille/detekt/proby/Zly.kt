package demo

class Zly {
    fun licz(a: Int, b: Int): Int {
        val magiczna = 42
        if (a == 1) {
            if (b == 2) {
                if (a + b == magiczna) {
                    return magiczna
                }
            }
        }
        return a + b
    }

    fun pusta() {
    }
}
