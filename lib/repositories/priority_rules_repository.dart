import 'package:civicconnect_ai/models/priority_engine.dart';

abstract class PriorityRulesRepository {
  PriorityRules get current;
  Stream<PriorityRules> watch();
  Future<void> save(PriorityRules rules);
}
