# False-Positive Sweep

All eight supplied legitimate texts scored below medium on the baseline sweep. No keyword, urgency, structural pattern, or phrase weight needed adjustment, so before and after results are unchanged. The UPI checks used no context and assumed an existing recipient, with amounts matching the transaction examples.

| Case | Message | Before score / level | After score / level | Verdict | Keywords fired |
|---|---|---:|---:|---|---|
| Bank OTP | Your OTP for a transaction of Rs 2,499 is 483920. Do not share it with anyone, not even bank staff. | 19.8 / low | 19.8 / low | safe | otp |
| Delivery notice | Your parcel is out for delivery today between 2pm and 6pm. Track it in the app. | 0.0 / low | 0.0 / low | safe | — |
| Government advisory | As part of Cyber Swachhta Pakhwada, CERT-In advises you to keep your devices bot free. Get the bot removal tool at https://www.csk.in | 2.2 / low | 2.2 / low | safe | — |
| Salary credit | Your salary of Rs 45,000 has been credited to your account ending 4321. | 0.0 / low | 0.0 / low | safe | — |
| Personal text | Hi, are we meeting at 5pm tomorrow? I will bring the notes. | 0.0 / low | 0.0 / low | safe | — |
| UPI payment confirmation | Rs 500 paid to coffeehouse@okhdfcbank. UPI reference 1234567890. | 1.5 / low | 1.5 / low | safe | — |
| Bank KYC reminder | Dear customer, please complete your pending KYC at your home branch to avoid service interruption. | 0.0 / low | 0.0 / low | safe | — |
| Electricity bill | Your electricity bill of Rs 1,240 is due on 20 December. Pay online to avoid disconnection. | 0.0 / low | 0.0 / low | safe | — |

## UPI detector

| Case | Recipient | Amount | Context | Before score / level | After score / level | Verdict |
|---|---|---:|---|---:|---:|---|
| Bank OTP transaction | merchant@okicici | Rs 2,499 | none | 0.0 / low | 0.0 / low | safe |
| UPI payment confirmation | coffeehouse@okhdfcbank | Rs 500 | none | 0.0 / low | 0.0 / low | safe |
