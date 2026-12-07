from crop_selection import crop_options, can_assess
for suggested in ("Rice", "Tomato", None, "Other", "Mango"):
    expected = ["Rice", "Tomato", "Other"] if suggested in ("Rice", "Tomato") else ["Other"]
    assert crop_options(suggested) == expected
    for choice in ("Rice", "Tomato", "Other", None, "Mango"):
        for confirmed in (True, False):
            assert can_assess(suggested, choice, confirmed) == (suggested in ("Rice", "Tomato") and choice == suggested and confirmed)
print("50 confirmation cases PASS")
