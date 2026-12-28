(* Adam: the second-moment estimate v_t follows the recursion
   v_t = beta2 * v_{t-1} + (1 - beta2) * g_t^2 (Kingma & Ba, 2015). The
   nonnegativity of the effective step quantity Gamma_t relies on
   t * v_t being nondecreasing; with a single large gradient g_1 = 10 and
   g_t = 0 afterwards, v_t decays geometrically and 11 * v_11 < 10 * v_10,
   so that monotonicity fails. It is restored by assuming v nondecreasing. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.

Definition beta2 : Q := 9#10.

(* One large gradient at t = 1, none afterwards. *)
Definition grad (t : nat) : Q :=
  if Nat.eqb t 1%nat then 10 else 0.

(* Second-moment recursion. *)
Fixpoint v (t : nat) : Q :=
  match t with
  | O => 0
  | S t' => beta2 * v t' + (1 - beta2) * (grad (S t') * grad (S t'))
  end.

Lemma qn_nonneg : forall n : nat, 0 <= qn n.
Proof. intros n. unfold qn, Qle. cbn. lia. Qed.
Print Assumptions qn_nonneg.

Lemma qn_succ : forall n : nat, qn (S n) == qn n + 1.
Proof. intros n. unfold qn, Qeq, Qplus. cbn. lia. Qed.
Print Assumptions qn_succ.

(* Basic property: the second-moment estimate is nonnegative. *)
Theorem second_moment_nonneg : forall t : nat, 0 <= v t.
Proof.
  assert (Hq : forall y : Q, 0 <= y * y) by (intros; nra).
  assert (Hnn : forall c x : Q, 0 <= c -> 0 <= x -> 0 <= c * x)
    by (intros; nra).
  assert (Hb : 0 <= beta2) by (unfold beta2; lra).
  assert (Hb' : 0 <= 1 - beta2) by (unfold beta2; lra).
  induction t as [| t IH].
  - cbn [v]. lra.
  - cbn [v].
    assert (H1 : 0 <= beta2 * v t) by (apply Hnn; assumption).
    assert (H2 : 0 <= (1 - beta2) * (grad (S t) * grad (S t)))
      by (apply Hnn; [exact Hb' | apply Hq]).
    lra.
Qed.
Print Assumptions second_moment_nonneg.

(* Numeric counterexample: the scaled quantity t * v_t strictly decreases
   between t = 10 and t = 11 (Gamma_t >= 0 is violated). *)
Lemma gamma_counterexample : (11 * v 11%nat < 10 * v 10%nat).
Proof. vm_compute. exact eq_refl. Qed.
Print Assumptions gamma_counterexample.

(* Negative statement: t * v_t is NOT nondecreasing along this gradient
   trajectory. *)
Theorem gamma_monotonicity_fails :
  ~ (forall t : nat, qn t * v t <= qn (S t) * v (S t)).
Proof.
  intro H.
  assert (Hle : (10 * v 10%nat <= 11 * v 11%nat)) by exact (H 10%nat).
  assert (Hlt : (11 * v 11%nat < 10 * v 10%nat)) by exact gamma_counterexample.
  lra.
Qed.
Print Assumptions gamma_monotonicity_fails.

(* Corrected statement: if the second moments are nondecreasing, then the
   scaled quantity t * v_t is nondecreasing as well. *)
Theorem nondecreasing_v_restores_gamma :
  forall t : nat,
    v t <= v (S t) -> qn t * v t <= qn (S t) * v (S t).
Proof.
  intros t Hv.
  assert (Hn : 0 <= v (S t)) by apply second_moment_nonneg.
  assert (HA : 0 <= qn t) by apply qn_nonneg.
  assert (E : qn (S t) == qn t + 1) by apply qn_succ.
  rewrite E.
  assert (E2 : (qn t + 1) * v (S t) == qn t * v (S t) + v (S t)) by ring.
  rewrite E2.
  nra.
Qed.
Print Assumptions nondecreasing_v_restores_gamma.
