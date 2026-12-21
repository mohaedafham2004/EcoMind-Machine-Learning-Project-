# EcoMind AI

**Predict. Optimize. Learn. Save Energy.**

EcoMind AI is an intelligent building energy consumption prediction and optimization system combining supervised machine learning, reinforcement learning, MLOps and an interactive virtual building simulator.

**Learning Mahine** · CCS4340 Machine Learning · SLTC Research University

| Student ID | Name | Responsibility |
| --- | --- | --- |
| CIT-24-01-0311 | M.F.M. Afham | Team Leader, Linear Regression, Backend, MLOps |
| CIT-24-01-0298 | A.S.M. Aasim | Random Forest, Simulation, Reinforcement Learning |
| CIT-24-01-0010 | M.S.M.Simak | Neural Network, Frontend, Virtual Room |

## Project Overview

The system aims to predict future electricity consumption and explore energy-efficient equipment control while maintaining occupant comfort.

An interactive website will represent a virtual university building. Users can manually control occupancy, air conditioners, computers, lights, fans, projectors, windows, weather and simulation time.

Three independently developed machine learning models will predict next-hour electricity consumption. Their performance will be compared, and the selected model will be integrated into the application.

A reinforcement learning agent will learn energy optimization strategies inside the simulated environment. MLOps will support experiment tracking, model versioning, deployment and monitoring.

## Project Objectives

- Predict next-hour building electricity consumption.
- Develop three different machine learning model families.
- Compare model performance and select the best model.
- Develop an animated interactive virtual room.
- Simulate energy consumption and indoor temperature.
- Implement manual and automated device controls.
- Develop a reinforcement learning energy optimizer.
- Compare traditional and AI-based energy control.
- Implement a reproducible MLOps workflow.
- Provide a complete working demonstration.

## System Architecture

The system consists of six main components

1. Dataset and feature engineering pipeline.
2. Supervised machine learning models.
3. Virtual building simulation engine.
4. Reinforcement learning optimization engine.
5. Backend API and MLOps infrastructure.
6. Interactive website and analytics dashboard.

## Team Responsibilities

### Afham — Team Leader, Backend and MLOps

- Project architecture and configuration.
- GitHub repository management.
- Shared dataset configuration.
- Independent Linear Regression model.
- Data preprocessing and feature engineering.
- Model training, tuning and evaluation.
- FastAPI backend.
- WebSocket communication.
- Model integration.
- MLflow experiment tracking.
- DVC dataset versioning.
- Automated training and evaluation.
- Model monitoring.
- Docker configuration.
- Final system integration.

### Aasim — Simulation and Reinforcement Learning

- Independent Random Forest model.
- Data preprocessing and feature engineering.
- Model training, tuning and evaluation.
- Python building simulation engine.
- Human occupancy simulation.
- Electrical device simulation.
- Energy consumption calculation.
- Indoor temperature simulation.
- Comfort evaluation.
- Gymnasium environment.
- Q-learning agent.
- Reward function design.
- Rule-based baseline controller.
- Scenario testing and optimization evaluation.

### Simak — Neural Network and Frontend

- Independent MLP Neural Network model.
- Data preprocessing and feature engineering.
- Neural network training and optimization.
- Model evaluation.
- React and TypeScript website.
- Animated virtual classroom.
- Human and device animations.
- Manual simulation controls.
- Energy analytics dashboard.
- Model comparison visualization.
- AI optimization visualization.
- MLOps monitoring interface.

## Dataset

Proposed dataset: Building Data Genome Project 2.

[Dataset repository](https://github.com/buds-lab/building-data-genome-project-2)

Requirements

- Minimum 5,000 rows after initial preprocessing.
- Minimum 10 usable input features.
- Verified dataset source and licence.
- Lecturer approval.
- Common prediction target and evaluation split.
- No data leakage.

### Proposed chronological data split

- Training: 60%
- Validation: 20%
- Testing: 20%

Proposed features include historical energy consumption, time, day, month, weather, lagged consumption, rolling averages and building metadata.

Dataset eligibility and feature availability must be verified before model development.

## Machine Learning Models

| Member | Model | Family |
| --- | --- | --- |
| Afham | Linear Regression | Linear and probabilistic |
| Aasim | Random Forest | Trees and margins |
| Simak | Multilayer Perceptron | Neural network |

All three members must independently complete data understanding, preprocessing, EDA, feature engineering, feature selection, model development, tuning and evaluation.

Evaluation metrics

- MAE
- RMSE
- R²
- Inference time
- Robustness
- Overfitting and underfitting analysis

## Virtual Room Simulator

The first development milestone is an interactive animated classroom that works without trained ML models.

### Planned controls and displays

- Add and remove humans.
- Add and remove electrical devices.
- Switch individual devices ON and OFF.
- Adjust AC temperature.
- Adjust fan speed.
- Open and close doors and windows.
- Change outdoor temperature and humidity.
- Change simulation time and speed.
- Start, pause, resume and reset the simulation.
- View live energy consumption.
- View indoor temperature.
- View device-level power consumption.
- Run predefined testing scenarios.

Initially, implement one classroom. Additional rooms can be introduced after the core simulator works.

## Simulation Modes

### Manual Mode

Users manually control humans, devices, weather and simulation conditions.

### Rule-Based Mode

Predefined rules automatically control equipment according to occupancy and temperature.

### AI Mode

The selected ML model predicts energy demand, while the RL agent recommends or performs simulated energy-control actions.

AI Mode will be integrated after the models are trained and validated.

## Reinforcement Learning

Proposed algorithm: Q-learning.

State variables

- Occupancy
- Indoor temperature
- Outdoor temperature
- Current time
- Device status
- Recent energy consumption

Actions

- Adjust AC settings.
- Switch lights ON or OFF.
- Adjust permitted equipment settings.

Reward

Minimize energy consumption while penalizing discomfort and constraint violations.

Compare the agent against fixed-schedule and rule-based controllers using identical simulation scenarios.

## MLOps

The MLOps workflow will include

Data validation → Preprocessing → Training → Evaluation → Model comparison → Model registration → Deployment → Monitoring → Reviewed retraining.

Tools

- MLflow
- DVC
- GitHub Actions
- Docker
- Python
- FastAPI

## Technology Stack

| Component | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite |
| Animation | SVG, Three.js, React Three Fiber |
| State management | Zustand |
| Visualization | Recharts |
| Backend | FastAPI |
| Communication | REST API, WebSocket |
| Machine Learning | Scikit-learn |
| Reinforcement Learning | Gymnasium, Q-learning |
| Data processing | Pandas, NumPy |
| Experiment tracking | MLflow |
| Data versioning | DVC |
| Version control | GitHub |
| Deployment | Docker, local environment |

## Development Roadmap

Phase 1 — Project configuration and architecture.

Phase 2 — Animated virtual classroom.

Phase 3 — Manual controls and simulation engine.

Phase 4 — Dataset preprocessing and feature engineering.

Phase 5 — Individual ML model training.

Phase 6 — Model evaluation and comparison.

Phase 7 — Reinforcement learning development.

Phase 8 — Backend and model integration.

Phase 9 — MLOps and monitoring.

Phase 10 — Testing, documentation, final presentation and viva.

## GitHub Collaboration

Recommended branches

- `main`
- `develop`
- `afham/configuration`
- `afham/linear-regression`
- `afham/backend`
- `afham/mlops`
- `aasim/random-forest`
- `aasim/simulation`
- `aasim/reinforcement-learning`
- `simak/neural-network`
- `simak/virtual-room`
- `simak/dashboard`
- `integration/final-system`

All members must maintain regular individual commits and use pull requests for integration.

## Ethics and Responsible AI

- Protect data privacy.
- Verify dataset licensing.
- Evaluate dataset bias.
- Prevent data leakage.
- Document simulation assumptions.
- Maintain occupant comfort constraints.
- Report model limitations honestly.
- Keep simulated data separate from the approved training dataset.
- Do not claim real-world energy savings based only on simulation.
- Verify compatibility between forecasting inputs and simulation outputs before integration.

## Expected Final Deliverables

- Three independently trained ML models.
- Model comparison and evaluation reports.
- Interactive animated virtual room.
- Manual and rule-based simulation modes.
- Reinforcement learning optimization agent.
- Working backend API.
- MLOps pipeline.
- Energy analytics dashboard.
- Shared GitHub repository.
- Final report and live demonstration.

## Project Status

Phase 0 — Project initialization.

No application code, trained models or simulation results have been produced yet.
