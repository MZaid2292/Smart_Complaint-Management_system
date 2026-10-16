String greetingFor(DateTime time) {
  final h = time.hour;
  if (h >= 5 && h < 12) return 'Good morning';
  if (h >= 12 && h < 17) return 'Good afternoon';
  if (h >= 17 && h < 19) return 'Good evening';
  return 'Good night';
}

DateTime nextGreetingChange(DateTime time) {
  for (final hour in const [5, 12, 17, 19]) {
    final boundary = DateTime(time.year, time.month, time.day, hour);
    if (boundary.isAfter(time)) return boundary;
  }
  return DateTime(time.year, time.month, time.day + 1, 5);
}
