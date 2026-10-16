import 'package:civicconnect_ai/viewmodels/shared/watch_cubit.dart';
import 'package:civicconnect_ai/models/contractor.dart';
import 'package:civicconnect_ai/models/work_job.dart';

typedef JobsCubit = WatchCubit<List<WorkJob>>;

typedef ContractorsCubit = WatchCubit<List<Contractor>>;
