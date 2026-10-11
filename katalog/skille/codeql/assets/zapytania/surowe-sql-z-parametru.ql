// skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/zapytania/surowe-sql-z-parametru.ql
/**
 * @name Parametr żądania w surowym zapytaniu SQL
 * @description Wartość z `pobierz_parametr` trafia do `surowe_sql` bez parametryzacji.
 * @kind path-problem
 * @problem.severity error
 * @security-severity 8.8
 * @precision high
 * @id danaco/surowe-sql-z-parametru
 * @tags security
 *       external/cwe/cwe-089
 */

import python
import semmle.python.ApiGraphs
import semmle.python.dataflow.new.DataFlow
import semmle.python.dataflow.new.TaintTracking

module ParametrDoSurowegoSql implements DataFlow::ConfigSig {
  predicate isSource(DataFlow::Node zrodlo) {
    zrodlo = API::moduleImport("wewnetrzne_ramy").getMember("pobierz_parametr").getACall()
  }

  predicate isSink(DataFlow::Node ujscie) {
    ujscie = API::moduleImport("wewnetrzne_ramy").getMember("surowe_sql").getACall().getArg(0)
  }
}

module Przeplyw = TaintTracking::Global<ParametrDoSurowegoSql>;

import Przeplyw::PathGraph

from Przeplyw::PathNode zrodlo, Przeplyw::PathNode ujscie
where Przeplyw::flowPath(zrodlo, ujscie)
select ujscie.getNode(), zrodlo, ujscie, "Surowe zapytanie SQL zawiera wartość z $@.", zrodlo.getNode(),
  "parametru żądania"

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `codeql` · danaco-id-0059 · plik `assets/zapytania/surowe-sql-z-parametru.ql`
