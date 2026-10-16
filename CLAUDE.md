# CivicConnect AI — project guide

Flutter app (Material 3, flutter_bloc Cubits, GoRouter) backed by Supabase.
`main.dart` builds `AppDependencies.live(...)` when started with
`--dart-define-from-file=supabase.local.json`; otherwise (debug builds and
tests) it uses the local sample workflow in `repositories/local/`.

## Architecture: layer-first MVVM

```
lib/
  main.dart        entry point: config check, Supabase.initialize, DI, runApp
  core/            app shell and cross-cutting setup (no business logic)
  models/          data classes + pure domain rules
  repositories/    everything that reads or writes data
  viewmodels/      Cubits and their state classes, by role
  views/           screens and widgets, by role
```

### Dependency rule

```
Views ──▶ ViewModels ──▶ Repositories ──▶ (Supabase / device / local store)
  │            │               │
  └────────────┴───────────────┴──▶ Models
```

- **Views only talk to ViewModels.** A widget reads state from a Cubit
  (`BlocBuilder` / `context.watch`) and calls Cubit methods. It must not call
  repository or Supabase methods itself. Views may *construct* a Cubit and
  pass it repositories from `context.read<…>()` — that is dependency wiring,
  not data access.
- **ViewModels only talk to Repositories.** Cubits never import
  `supabase_flutter`, `http`, `geolocator` or `image_picker`; they call
  repository / service interfaces.
- **Repositories return Models.** Rows, JSON and storage paths are mapped to
  `models/` types inside `repositories/` and never leak upward.
- Models depend on nothing above them.
- Imports use `package:civicconnect_ai/...` (no relative imports across
  folders). File names are snake_case; class names match their files.

### What goes where

| Folder | Contents |
|---|---|
| `core/app.dart` | `CivicConnectApp`: providers + `MaterialApp.router` |
| `core/router/` | GoRouter routes and the session/role redirect guard |
| `core/di/` | `AppDependencies` — the composition root (live and local wiring) |
| `core/config/` | `AppConfig` (non-secret settings), `SupabaseConfig` (reads `SUPABASE_URL` / `SUPABASE_ANON_KEY`, refuses service_role keys) |
| `core/theme/` | `AppTheme` (light/dark, `CivicPalette`) and design tokens (`Space`, `Radii`, `Breakpoints`, `Motion`) |
| `core/utils/` | Pure helpers: formatters, geo, text similarity, greeting time rules |
| `core/backend_mode.dart` | `BackendMode` (live vs local) used to keep labels truthful |
| `models/` | `Complaint`, `WorkJob`, `Contractor`, `UserProfile`, `AppNotification`, `AppRole`/`Actor`, `MediaAttachment`, `AdminStats`, `WorkflowException`; pure rule engines that define model types: `category_classifier`, `duplicate_detector`, `priority_engine`, `complaint_workflow`, `job_workflow`, `permissions` |
| `repositories/` | Interfaces (`AuthRepository`, `SessionRepository`, `ComplaintRepository`, `JobRepository`/`ContractorRepository`, `NotificationRepository`, `PriorityRulesRepository`) and the use-case facades the Cubits call (`ComplaintService`, `JobService`) |
| `repositories/supabase/` | Supabase implementations and infrastructure: `DbGateway`, `MediaStore` (private Storage + signed URLs), `DbCodec` (DB ↔ model mapping), `db_errors`, `LiveCollection`, `LiveSync` (Realtime + polling), `Supabase*Repository`, `Supabase*Service`, `ContractorApplications` |
| `repositories/local/` | In-memory sample workflow for development/tests (`Mock*Repository`, `DemoSeed`, `LocalSessionRepository`) |
| `repositories/device/` | Device / external data sources: `LocationService`, `MediaPickerService` (camera + gallery), `ReverseGeocoder` (OSM Nominatim) |
| `viewmodels/auth/` | `SessionCubit`, `LoginRoleCheck` |
| `viewmodels/citizen/` | `CreateComplaintCubit` |
| `viewmodels/admin/` | `DuplicateReviewCubit`, `PriorityRulesCubit` |
| `viewmodels/shared/` | Cubits used by several roles: `WatchCubit`, `ComplaintListCubit`, `ComplaintDetailCubit`, `JobDetailCubit`, `JobsCubit`/`ContractorsCubit` |
| `views/auth/` | Welcome, sign-in/sign-up (role selector, contractor application), demo role selection |
| `views/citizen/` | Citizen home, report form, map location picker |
| `views/admin/` | Admin home tabs (overview, queue, duplicates, work, rules), inspection, admin dialogs |
| `views/contractor/` | Contractor home tabs |
| `views/shared/` | Screens used by several roles: role shell/home, complaint detail, job detail, notifications, transparency |
| `views/shared_widgets/` | Reusable widgets: `Civic*` components, navigation, map, media, badges, cards, timeline, smart insights, `TimeGreeting` |

### Known exceptions to fix later

These views still call a repository/service directly instead of going
through a Cubit (none of them call Supabase directly):

- `views/admin/work_tab.dart` — Approve/Reject calls `JobService.setContractorStatus`.
- `views/shared/complaint_detail_screen.dart` — assign dialog calls `ContractorRepository.listContractors`; reads `ComplaintService.rules`.
- `views/citizen/create_complaint_screen.dart` — reads `ComplaintService.rules`.
- `views/shared/notifications_screen.dart` — "Mark all read" calls `NotificationRepository.markAllRead`.

New code must follow the dependency rule; move these behind a Cubit method
when those screens are next touched.

## Commands

```powershell
flutter analyze
flutter test                     # includes golden baselines in test/golden
flutter run -d chrome --dart-define-from-file=supabase.local.json
flutter build apk --release --dart-define-from-file=supabase.local.json
```

`supabase.local.json` (anon/publishable key only) and built `*.apk` files are
git-ignored — never commit them. SQL changes are delivered as reviewed scripts
in `supabase/migrations/` and are run manually in the Supabase SQL Editor.
