> [!IMPORTANT]
> This repository is a **template/example** of how GitHub Actions can be used with GoodData environments.
> It is not production-ready by default and must be reviewed and tailored for each client use case.
> Validate security, permissions, and deployment behavior, and test everything in non-production first.

# GoodData Solution CI/CD with GitHub Actions

This repository contains GitHub Actions workflows designed to manage GoodData solution code across development (DEV) and production (PROD) environments. The workflows enable versioning, backup, collaboration, and automated deployment of Logical Data Models (LDM) and Analytics Models.

## GoodData Parent Workspace Structure

**Important**: A GoodData Parent workspace is defined by four main parts, all of which can be extracted as JSONs:

1. **Logical Data Model** - Defines the data structure, datasets, attributes, facts, and relationships
2. **Analytics Model** - Contains dashboards, insights, metrics, and filters - objects that reference the Logical Data Model
3. **Workspace Data Filter Configuration** - Defines data filtering rules applied to the workspace
4. **Data Source Configuration** - Contains connection details and configuration for data sources

## Overview

The GitHub Actions in this repository provide a complete CI/CD pipeline for GoodData solutions, allowing teams to:

- Version control GoodData workspace configurations
- Automate deployments from DEV to PROD environments
- Collaborate on workspace changes through Git workflows
- Maintain backups of workspace configurations

### Key Features

- **YAML-based Configuration**: The system uses the GoodData Python SDK to convert JSON API responses into YAML files, making workspace configurations easier to read and manage in Git.
- **Parent Workspace Support**: These workflows are designed for Parent workspaces. For Child workspaces, specialized GitHub Actions should be developed.
- **Automated Backup and Restore**: Automatic backup and restoration capabilities for workspace configurations.

### Backup Scope

**Important**: These actions do not back up the entire GoodData solution. The following components are excluded as they are not expected to change frequently:

- Workspace Data Filters configuration
- Data Sources

When executing the "1_Create new branch and workspace" action, Workspace Data Filters are automatically created from definition of Workspace data filters in the master workspace.

## Error Handling

### Technical Errors

When workspace updates are executed (actions 2b and 3), the good data workspace is updated with models stored in the GitHub repository. The update process follows a two-step sequence:

1. **Logical Data Model Update**: The logical data model is updated first.
2. **Analytics Model Update**: After the logical data model update succeeds, the analytics model is updated (because the analytics model contains objects that reference the logical data model).

**Error Handling**:

- **If the logical data model update fails**: No error handling is required. The old logical data model remains unchanged, and the process stops without updating the analytics model.

- **If the logical data model update succeeds but the analytics model update fails**: The Python script automatically restores the original logical data model version. This error handling is critical to prevent an inconsistent state where a new logical data model would coexist with an old analytics model that references the previous logical data model structure.

This ensures that failed deployments do not leave workspaces in an inconsistent state.

### Data Deletion Warnings

**Critical**: If you delete an object (e.g., dataset or attribute) from the LDM, all dependent objects in the Analytics Model will also be deleted and cannot be automatically restored.

**Before deleting LDM objects**, we strongly recommend:

1. Backing up the Analytics Model for the parent workspace
2. Backing up the Analytics Model for all child workspaces
3. Verifying that no custom insights or metrics depend on the objects you plan to remove

Custom insights or metrics created specifically for client workspaces will be permanently deleted if they depend on removed LDM objects.

### Reverting to Previous Versions

If a business error occurs in your released solution and you need to revert to an older version:

1. Use action 4 (Revert merge commit) to revert your master branch to the desired version
2. Manually release the reverted version first to DEV master and after that to PROD again using actions 2b and 3

## Prerequisites

Before setting up this repository, ensure the following requirements are met:

### GoodData Environment Configuration

To ensure successful synchronization between DEV and PROD environments, certain components must have the same ID in both environments:

- **Data Source**: The Data Source ID must be the same in both DEV and PROD environments.
- **Master Workspace**: The Master Workspace ID must be `"master"` in both DEV and PROD environments.
- **Workspace Data Filters**: The Workspace Data Filters ID must be the same in both DEV and PROD environments.

**Important Note**: If you want to create any of these components (workspace, data source, or workspace data filters) with a specific ID, you must do so via the GoodData API, not through the UI. The UI does not allow you to specify custom IDs when creating these objects.

### Permissions Configuration

**Important**: When the analytics model is downloaded, it contains a permissions section in its metadata. This section includes information about the user or user group who created the dashboard and who has access to that dashboard.

**Potential Issue**: When releasing from DEV to PROD environment, if you try to push a dashboard with a permissions section containing a user ID (or user group ID) that exists only in DEV and the user with the same user ID (or user group ID) does not exist in PROD, the release will fail.

**Best Practice Solution**: 

1. Create a user group with the same ID in both DEV and PROD environments (this can be done via the GoodData API, which allows you to define the user group ID when creating the group).
2. Assign this group to all dashboards in both environments.

This approach ensures that you can safely sync analytics models of workspaces between DEV and PROD without encountering permission errors, as the user group IDs will be consistent across both environments.

### Repository Requirements

- GitHub repository with Actions enabled
- Appropriate permissions to configure GitHub Secrets and Variables

## Repository Setup

Follow these steps to configure the repository for use with GoodData:

### Step 1: Configure Workflow Permissions

1. Navigate to your repository settings
2. Go to **Settings > Actions > General > Workflow Permissions**
3. Set permissions to **Read and write permissions**

### Step 2: Configure Secrets and Variables

#### Secrets

Configure the following secrets in **Settings > Secrets and variables > Actions > Secrets**:

- **`API_GD_DEV`**: Your GoodData Bearer token generated in the DEV domain (Settings > API tokens)
- **`API_GD_PROD`**: Your GoodData Bearer token generated in the PROD domain (Settings > API tokens)

#### Variables

Configure the following variables in **Settings > Secrets and variables > Actions > Variables**:

- **`GOODDATA_DEV_URL`**: Your DEV environment URL (e.g., `https://example-dev.cloud.gooddata.com/`)
- **`GOODDATA_PROD_URL`**: Your PROD environment URL (e.g., `https://example.cloud.gooddata.com/`)

### Step 3: Set Up Master Workspace

1. Create a parent workspace in both DEV and PROD environments
2. The workspace name and ID must be `"master"`
   - **Note**: If you wish to use a different ID or support multiple Parent-Child hierarchies, you will need to modify the GitHub Actions logic, as the current workflows expect only one Parent workspace.

### Step 4: Configure Master Workspace

1. Connect the data source to the master workspace
2. Set up Workspace Data Filters (if necessary)
3. Create the Logical Data Model (LDM)
4. Create objects in the Analytics Model (dashboards, insights, metrics)

### Step 5: Initialize Repository

1. Execute the GitHub Action **"2a_Update branch from GD workspace"**
2. Select the `"master"` branch from the dropdown menu
3. The repository will be updated with objects from your master workspace

## GitHub Actions Overview

### Manual Actions

These workflows require manual triggering through the GitHub Actions interface:

#### 1. Create New Branch and Workspace

Creates a new branch in the repository and a corresponding workspace with the same name and ID in the DEV environment.

**When to use**: Start working on a new feature (dashboard, insight, metric, dataset..).

#### 2a. Update Branch from GoodData Workspace

Backs up the current state of a workspace (LDM and Analytics Model) to the specified branch in the repository.

**When to use**: Capture the current state of a workspace after making changes in the GoodData UI.

#### 2b. Update GoodData Workspace from Branch

Updates the workspace in the DEV environment using the LDM and Analytics Model from the specified branch.

**When to use**: Apply changes from a branch to a workspace in the DEV environment.

#### 3. Release from DEV to PROD

Releases a workspace from the DEV environment to the PROD environment.

**When to use**: Deploy a tested solution from development to production.

#### 4. Revert Merge Commit

Reverts a merge commit in the repository to restore a previous version of the solution.

**When to use**: Roll back to a previous version after identifying issues in a merged solution.

### Automated Actions

These workflows are triggered automatically based on repository events:

#### Auto Delete Workspace for Removed Branch

Automatically deletes the corresponding workspace in the DEV environment when a branch is deleted in the repository.

**Trigger**: Branch deletion event

#### Auto Update Master Workspace on Merge

Automatically updates the master workspace in the DEV environment with changes from a branch when a pull request is merged into the master branch.

**Trigger**: Push to master branch (only if changes are detected in the `gooddata_models` directory)

**Note**: This action only runs when files in the `gooddata_models` directory have changed, preventing unnecessary updates when only supporting files (e.g., Python scripts, documentation) are modified.
