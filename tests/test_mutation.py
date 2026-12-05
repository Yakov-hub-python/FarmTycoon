from logic.mutation import reward_for_mutation

def test_reward_for_mutation_common():
    reward = reward_for_mutation('wheat', 'common', 2, 1.0)
    assert reward == 36

def test_reward_for_mutation_gold():
    reward = reward_for_mutation('wheat', 'gold', 2, 1.0)
    assert reward == 108