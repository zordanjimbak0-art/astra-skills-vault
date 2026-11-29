---
name: flutter-dart-mobile
description: Flutter mobile app with Riverpod, go_router, Dio HTTP, Hive local storage
tags: [flutter, dart, mobile, riverpod, go_router, dio, hive, ios, android]
tier: on-demand
version: 1.0.0
---

# Flutter Mobile — Riverpod + go_router

## pubspec.yaml
```yaml
dependencies:
  flutter_riverpod: ^2.5.1
  riverpod_annotation: ^2.3.5
  go_router: ^14.0.0
  dio: ^5.4.3
  hive_flutter: ^1.1.0
  freezed_annotation: ^2.4.1
  json_annotation: ^4.9.0
dev_dependencies:
  build_runner: ^2.4.9
  riverpod_generator: ^2.4.3
  freezed: ^2.5.2
  json_serializable: ^6.8.0
```

## main.dart
```dart
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Hive.initFlutter();
  runApp(const ProviderScope(child: MyApp()));
}

class MyApp extends ConsumerWidget {
  const MyApp({super.key});
  @override
  Widget build(BuildContext ctx, WidgetRef ref) {
    final router = ref.watch(routerProvider);
    return MaterialApp.router(
      title: 'My App',
      routerConfig: router,
      theme: ThemeData(colorSchemeSeed: Colors.blue),
    );
  }
}
```

## Riverpod Provider
```dart
@riverpod
class UserNotifier extends _$UserNotifier {
  @override Future<User?> build() async => null;

  Future<void> login(String email, String password) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      return ref.read(authRepositoryProvider).login(email, password);
    });
  }
  void logout() => state = const AsyncData(null);
}
```

## go_router with Auth
```dart
@riverpod
GoRouter router(RouterRef ref) {
  final userState = ref.watch(userNotifierProvider);
  return GoRouter(
    initialLocation: '/home',
    redirect: (ctx, state) {
      final loggedIn = userState.valueOrNull != null;
      if (!loggedIn && state.matchedLocation != '/login') return '/login';
      if (loggedIn && state.matchedLocation == '/login') return '/home';
      return null;
    },
    routes: [
      GoRoute(path: '/login', builder: (c, s) => const LoginPage()),
      GoRoute(path: '/home', builder: (c, s) => const HomePage()),
    ],
  );
}
```

## Commands
```bash
dart run build_runner build --delete-conflicting-outputs
flutter run
flutter build apk --release
flutter build ios --release
```