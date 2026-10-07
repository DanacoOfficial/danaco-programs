package pl.danaco.przyklad

data class Faktura(val numer:Int,val klient:String) {
    fun opisz():String{
        return "Faktura "+numer+" dla "+klient
    }
}

fun main() {
val f=Faktura(1,"Testowy klient")
println(f.opisz())
}
