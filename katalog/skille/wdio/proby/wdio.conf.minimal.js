// PUŁAPKA POTWIERDZONA TESTEM: ten install wdio zawiera tylko @wdio/cli i
// pakiet standalone "webdriverio" - BRAK @wdio/local-runner, @wdio/mocha-framework
// itd. "wdio run" z tym plikiem kończy się natychmiast błędem
// "Couldn't find plugin 'local' runner ...". Prawdziwa praca odbywa się przez
// standalone remote() (patrz test-remote-A.js/test-remote-B.js), nie przez CLI
// test-runner. Ten plik służy WYŁĄCZNIE do udokumentowania tego ograniczenia.
exports.config = {
  runner: 'local',
  specs: ['./spec-pusty.js'],
  capabilities: [{ browserName: 'chrome' }],
  framework: 'mocha',
};
