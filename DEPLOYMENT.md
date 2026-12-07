# Deployment guide

1. Create an empty private repository at https://github.com/new named `smart-plant-disease-detection`. Upload the **contents** of this extracted directory, including `.streamlit`, `assets` and `model` folders. Do not upload the ZIP itself or the raw training datasets. Commit to `main`.
2. Sign into https://share.streamlit.io with GitHub. Authorize access to the repository (including private repository permissions as needed).
3. Choose Create app / Deploy a public app from GitHub (or the applicable existing-repository option). Choose your repository, `main` branch and `app.py` as the entrypoint. In Advanced settings select Python 3.12. No secrets needed. Set the custom subdomain to `smart-plant-disease-detection` if available, or `smart-plant-disease-detection-diu` if not.
4. Deploy. Read build logs for errors. Once running, under app settings > Sharing, select public visibility if you want reviewers to access without sign-in. A private GitHub repository does not have to be made public.
5. In an incognito browser, verify the actual assigned HTTPS link, Bengali text, desktop/mobile rendering, rice and tomato image inference, crop mismatch and inconclusive policy. These are functional tests, not ground-truth accuracy measurements. If the app is sleeping, wake it before the demonstration. Keep the offline version available.

Do not put passwords, tokens, personal information, or raw training archives into GitHub. No domain purchase, credit card or paid GPU is required for this plan. Provider quotas, availability and visibility controls apply.

Official docs: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
