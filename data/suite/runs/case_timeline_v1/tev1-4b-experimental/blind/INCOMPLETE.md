Not part of the plan: under the staged rule (suite README, "Choosing a model to add") tev1-4b's gate runs were to be
skipped, because its legal test-half AUC (0.9443) was below the leader's minus 0.03 (0.9700). The controller that was
meant to stop the batch before this run started killed it too late: the ledger records 21 requests dispatched and 17
completed ok (4 in flight when stopped). Not scored: a partial run is not a result. Lesson: stop a batch by running
its stages explicitly, not by killing a running shell script from outside.
