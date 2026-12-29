import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:barman_trading_journal/mobile/features/auth/auth_screen.dart';
import 'package:barman_trading_journal/mobile/features/dashboard/dashboard_screen.dart';
import 'package:barman_trading_journal/mobile/features/trades/trades_screen.dart';
import 'package:barman_trading_journal/mobile/features/analytics/analytics_screen.dart';
import 'package:barman_trading_journal/mobile/features/settings/settings_screen.dart';

/// App-wide providers
final isDarkModeProvider = StateProvider<bool>((ref) => false);
final currentUserProvider = StateProvider<String?>((ref) => null);

/// GoRouter configuration
final goRouter = GoRouter(
  initialLocation: '/login',
  routes: [
    GoRoute(
      path: '/login',
      builder: (context, state) => const AuthScreen(),
    ),
    GoRoute(
      path: '/dashboard',
      builder: (context, state) => const DashboardScreen(),
    ),
    GoRoute(
      path: '/trades',
      builder: (context, state) => const TradesScreen(),
    ),
    GoRoute(
      path: '/analytics',
      builder: (context, state) => const AnalyticsScreen(),
    ),
    GoRoute(
      path: '/settings',
      builder: (context, state) => const SettingsScreen(),
    ),
  ],
);

void main() async {
  // Initialize shared preferences
  await sharedPreferencesInit();

  runApp(
    const BarmanTradingJournal(),
  );
}

void sharedPreferencesInit() async {
  // Initialize encrypted shared preferences
}

class BarmanTradingJournal extends ConsumerWidget {
  const BarmanTradingJournal({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isDark = ref.watch(isDarkModeProvider);
    final user = ref.watch(currentUserProvider);

    // Handle authentication state
    if (user == null) {
      // Not logged in, show auth screen
      return const MaterialApp(home: AuthScreen());
    }

    // Toggle dark mode based on system setting or user preference
    // This is a simple implementation; in production, persist user preference
    final systemBrightness = WidgetsBinding.instance.platformDispatcher.implicitView.platformBrightness;
    final isSystemDark = systemBrightness == Brightness.dark;
    // Use user preference if set, otherwise system setting
    final effectiveDark = isDark ?? isSystemDark;

    return MaterialApp(
      title: 'Barman Trading Journal',
      theme: ThemeData(
        brightness: Brightness.light,
        useMaterial3: true,
        colorScheme: ColorScheme.light(
          primary: const Color(0xFF1976D2),
          onPrimary: Colors.white,
          surface: Colors.white,
          onSurface: Colors.black,
        ),
        scaffoldBackgroundColor: Colors.white,
        textTheme: const TextTheme(
          displayLarge: TextStyle(fontSize: 32, fontWeight: FontWeight.bold),
          displayMedium: TextStyle(fontSize: 24, fontWeight: FontWeight.w600),
          bodyLarge: TextStyle(fontSize: 16, color: Colors.black87),
          bodyMedium: TextStyle(fontSize: 14, color: Colors.black87),
        ),
      ),
      darkTheme: ThemeData(
        brightness: Brightness.dark,
        useMaterial3: true,
        colorScheme: ColorScheme.dark(
          primary: const Color(0xFF1976D2),
          onPrimary: Colors.white,
          surface: const Color(0xFF121212),
          onSurface: Colors.white,
        ),
        scaffoldBackgroundColor: const Color(0xFF121212),
        textTheme: const TextTheme(
          displayLarge: TextStyle(fontSize: 32, fontWeight: FontWeight.bold, color: Colors.white),
          displayMedium: TextStyle(fontSize: 24, fontWeight: FontWeight.w600, color: Colors.white),
          bodyLarge: TextStyle(fontSize: 16, color: Colors.white70),
          bodyMedium: TextStyle(fontSize: 14, color: Colors.white70),
        ),
      ),
      themeMode: effectiveDark ? ThemeMode.dark : ThemeMode.light,
      home: const AuthGate(),
      navigatorKey: GoRouterObserver.navigatorKey,
      onGenerateRoute: goRouter.routerDelegate,
    );
  }
}

/// Auth gate - checks if user is logged in
class AuthGate extends ConsumerWidget {
  const AuthGate({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(currentUserProvider);

    if (user != null) {
      // User is logged in, show main app with bottom navigation
      return const MainScreen();
    }

    // User not logged in, show login screen
    return const AuthScreen();
  }
}

/// Main screen with bottom navigation bar
class MainScreen extends ConsumerWidget {
  const MainScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      body: GoRouterNavigator(
        router: GoRouter(
          initialLocation: '/dashboard',
          routes: [
            GoRoute(
              path: '/dashboard',
              builder: (context, state) => const DashboardScreen(),
            ),
            GoRoute(
              path: '/trades',
              builder: (context, state) => const TradesScreen(),
            ),
            GoRoute(
              path: '/add-trade',
              builder: (context, state) => const AddTradeScreen(),
            ),
            GoRoute(
              path: '/analytics',
              builder: (context, state) => const AnalyticsScreen(),
            ),
            GoRoute(
              path: '/settings',
              builder: (context, state) => const SettingsScreen(),
            ),
          ],
        ),
      ),
      bottomNavigationBar: const BottomNavBar(),
    );
  }
}

/// Bottom navigation bar
class BottomNavBar extends ConsumerWidget {
  const BottomNavBar({super.key});

  @override
  Widget build(BuildContext context) {
    final selectedIndex = context.watch<BottomNavigationBarIndexProvider>();

    return BottomNavigationBar(
      currentIndex: selectedIndex.state,
      onTap: (index) {
        selectedIndex.state = index;
      },
      items: const [
        BottomNavigationBarItem(
          icon: Icon(Icons.dashboard_outlined),
          activeIcon: Icon(Icons.dashboard),
          label: 'Dashboard',
        ),
        BottomNavigationBarItem(
          icon: Icon(Icons.trending_up_outlined),
          activeIcon: Icon(Icons.trending_up),
          label: 'Trades',
        ),
        BottomNavigationBarItem(
          icon: Icon(Icons.add_circle_outline),
          activeIcon: Icon(Icons.add_circle),
          label: 'Add Trade',
        ),
        BottomNavigationBarItem(
          icon: Icon(Icons.bar_chart_outlined),
          activeIcon: Icon(Icons.bar_chart),
          label: 'Analytics',
        ),
        BottomNavigationBarItem(
          icon: Icon(Icons.settings_outlined),
          activeIcon: Icon(Icons.settings),
          label: 'Settings',
        ),
      ],
    );
  }
}

/// GoRouter navigator widget
class GoRouterNavigator extends StatefulWidget {
  final GoRouter router;
  const GoRouterNavigator({required this.router, super.key});

  @override
  State<GoRouterNavigator> createState() => _GoRouterNavigatorState();
}

class _GoRouterNavigatorState extends State<GoRouterNavigator> {
  @override
  void initState() {
    super.initState();
    // Initialize router
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: NavigationWrapper(
        navigatorKey: GoRouterObserver.navigatorKey,
        router: widget.router,
      ),
    );
  }
}

/// Wrapper that integrates GoRouter with Scaffold
class NavigationWrapper extends StatelessWidget {
  final GoRouter router;
  final GlobalKey<NavigatorState> navigatorKey;
  const NavigationWrapper({required this.navigatorKey, required this.router, super.key});

  @override
  Widget build(BuildContext context) {
    // Use GoRouteConfiguration to build the navigator
    return Navigation.goRoute(
      navigatorKey: navigatorKey,
      router: router,
      pages: const [
        DashboardRoute(),
        TradesRoute(),
        AddTradeRoute(),
        AnalyticsRoute(),
        SettingsRoute(),
      ],
    );
  }
}

// Route constants
class DashboardRoute extends MaterialPage {
  const DashboardRoute() : super(key: ValueKey('dashboard'));
}

class TradesRoute extends MaterialPage {
  const TradesRoute() : super(key: ValueKey('trades'));
}

class AddTradeRoute extends MaterialPage {
  const AddTradeRoute() : super(key: ValueKey('add-trade'));
}

class AnalyticsRoute extends MaterialPage {
  const AnalyticsRoute() : super(key: ValueKey('analytics'));
}

class SettingsRoute extends MaterialPage {
  const SettingsRoute() : super(key: ValueKey('settings'));
}

/// Observer for GoRouter
class GoRouterObserver extends NavigatorObserver {
  static final GlobalKey<NavigatorState> navigatorKey = GlobalKey<NavigatorState>();

  @override
  void didPop() {
    // Handle back navigation
  }
}

// Provider for bottom nav index
class BottomNavigationBarIndexProvider extends StateNotifier<int> {
  BottomNavigationBarIndexProvider() : super(0);

  void setIndex(int index) => state = index;
}