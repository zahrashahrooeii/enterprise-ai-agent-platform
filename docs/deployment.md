# Deployment to Azure

## 1. Microsoft Entra ID app registration

Use one app registration for both the dashboard (SPA) and the API. This keeps the setup small.

1. **Create** an app registration named `enterprise-agent-api` (single tenant).
2. **Expose an API:** set the Application ID URI to `api://<client-id>`, then add the scope `access_as_user` (enabled for users and admins).
3. **App roles:** create two roles, `admin` and `viewer`, with allowed member type "Users/Groups". Assign real users to them. Users without a role cannot use the API.
4. **Token version:** in the manifest set `"requestedAccessTokenVersion": 2`.
5. **Authentication (SPA):** add redirect URIs `http://localhost:8001/` for local testing and `https://<apiFqdn>/` for Azure. Enable the single-page application platform.
6. **Permissions:** grant the app's own `access_as_user` scope to itself, or grant admin consent if your tenant requires it.

## 2. GitHub Actions to Azure (OIDC, no stored passwords)

1. Create a second app registration for CI (for example `github-deployer`).
2. Add a federated credential for the GitHub repository and the `main` branch.
3. Give that service principal the **Contributor** role on the resource group, or on the subscription for the first deployment.
4. Add these repository secrets:
   - `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`
   - `ENTRA_TENANT_ID`, `ENTRA_CLIENT_ID` (from step 1)
   - `API_KEYS` (a value you choose; used only if you switch to apikey mode)

## 3. Deploy

Push to `main` or run the **deploy** workflow manually. The workflow creates the infrastructure, builds the image in ACR and deploys the new image.

If the first deployment fails with an image-pull error, run the workflow again. The AcrPull role is assigned during the same deployment, so the first pull can fail before the role is ready.

## 4. Cost control

- The container app scales to zero when idle (`minReplicas: 0`).
- Create a budget alert in Cost Management before you deploy.
- Delete the resource group when the demo is no longer needed: `az group delete -n rg-enterprise-agent-platform`.
