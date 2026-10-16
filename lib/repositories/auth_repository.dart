import 'package:civicconnect_ai/models/user_profile.dart';

abstract class AuthRepository {
  Stream<AuthEvent> get events;
  UserProfile? get currentProfile;

  Future<UserProfile?> restore();
  Future<UserProfile> signIn(String email, String password);

  Future<SignUpResult> signUp(String name, String email, String password);

  Future<List<MunicipalityOption>> listMunicipalities();

  Future<ContractorSignUpOutcome> signUpContractor(String name, String email,
      String password, ContractorApplication application);
  Future<void> signOut();
  Future<void> sendPasswordReset(String email);
  Future<void> updatePassword(String newPassword);
}
