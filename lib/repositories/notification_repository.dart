import 'package:civicconnect_ai/models/app_notification.dart';

abstract class NotificationRepository {
  Stream<List<AppNotification>> watchFor(String recipientId);
  Future<void> add(AppNotification notification);
  Future<void> markAllRead(String recipientId);
}
