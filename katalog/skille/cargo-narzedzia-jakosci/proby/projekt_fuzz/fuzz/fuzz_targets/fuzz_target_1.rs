#![no_main]
use libfuzzer_sys::fuzz_target;
fuzz_target!(|data: &[u8]| {
    let _ = projekt_fuzz::parsuj_naglowek(data);
});
