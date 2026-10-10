// skill: flutter · danaco-id: danaco-id-0940 · program: flutter · plik: assets/szablon-ekranu/test/flutter_test_config.dart
import 'dart:async';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

/// Test domyślnie rysuje każdy krój prostokątami (Ahem). Bez ładowania prawdziwych
/// krojów złote zrzuty i pomiar przepełnień nie mówią nic o wyglądzie.
Future<void> testExecutable(FutureOr<void> Function() testMain) async {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dane = File('assets/kroje/Figtree.ttf').readAsBytesSync();
  final ladowarka = FontLoader('Figtree')
    ..addFont(Future.value(ByteData.sublistView(dane)));
  await ladowarka.load();
  await testMain();
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `flutter` · danaco-id-0940 · plik `assets/szablon-ekranu/test/flutter_test_config.dart`
