# Static handwriting deployment

The browser build ports the original recurrent inference model to a Web Worker. It fetches the same site's model assets once and renders locally, with no Python server, account requirement, or requests containing typed text. It deliberately keeps Spotify out.

The pages-preview branch runs a private GitHub Actions test with the original checkpoint and publishes a private QA artifact. It does not deploy the site. The artifact includes inference weights; it does not include optimizer tensors, individual priming style files, the original source checkout, credentials, or unrelated images.

**Before any public deploy, confirm that the owner approves making these weights downloadable.** A private source repo does not make the deployed web assets private. After approval, enable GitHub Pages with GitHub Actions as the source for a repository with Pages access, publish the verified browser-dist directory as the Pages artifact, set handwriting.drakehooks.com as the custom domain, and add its DNS CNAME to the account’s GitHub Pages hostname. Do not change the apex DNS or existing portfolio deployment.
