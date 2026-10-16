import 'dart:async';
import 'package:flutter/widgets.dart';
import 'package:civicconnect_ai/core/utils/greeting.dart';

class TimeGreeting extends StatefulWidget {
  const TimeGreeting({
    super.key,
    required this.name,
    this.style,
    this.clock = DateTime.now,
  });

  final String name;
  final TextStyle? style;
  final DateTime Function() clock;

  @override
  State<TimeGreeting> createState() => _TimeGreetingState();
}

class _TimeGreetingState extends State<TimeGreeting> {
  Timer? _timer;
  late final AppLifecycleListener _lifecycle;

  @override
  void initState() {
    super.initState();
    _lifecycle = AppLifecycleListener(onResume: _refresh);
    _schedule();
  }

  void _schedule() {
    _timer?.cancel();
    final now = widget.clock();
    _timer = Timer(
        nextGreetingChange(now).difference(now) + const Duration(seconds: 1),
        _refresh);
  }

  void _refresh() {
    if (!mounted) return;
    setState(() {});
    _schedule();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _lifecycle.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) =>
      Text('${greetingFor(widget.clock())}, ${widget.name}',
          style: widget.style);
}
