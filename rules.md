# Nutrition rules: pending supervisor approval

The SRS (assumption 5) requires the formula and macro rules to be approved before final implementation.

| Rule | Value | Type |
|------|-------|------|
| BMR | Mifflin-St Jeor (default) or revised Harris-Benedict | Published formulas |
| TDEE | BMR x activity multiplier (1.2, 1.375, 1.55, 1.725, 1.9) | Published convention |
| Goal adjustment | weekly rate (kg) x 7700 / 7 kcal per day | Design choice (7700 kcal per kg body fat is a common approximation) |
| Default weekly rate | 0.5 kg/week when the profile has none | Design choice |
| Daily deficit cap | 1000 kcal | Design choice |
| Daily surplus cap | 700 kcal | Design choice |
| Calorie floor | 1500 (male), 1200 (female) | Common general guidance |
| Protein | 1.8 g/kg (lose), 1.6 g/kg (maintain, gain) | Common general guidance |
| Fat | 25% of calories | Design choice, inside the commonly cited 20-35% range |
| Carbohydrate | remaining calories | Derived |

Limitations: estimates only, not medical advice. Formulas ignore body composition, medical conditions, pregnancy and age under 15 or over 90 (rejected as input).