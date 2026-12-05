---
authors: "Zeidman P, Jafarian A, Seghier ML, Litvak V, Cagnan H, Price CJ, Friston KJ"
year: 2019
title: "A guide to group effective connectivity analysis, part 2: Second level analysis with PEB"
journal: "NeuroImage"
issue: ""
pages: ""
doi: "10.1016/j.neuroimage.2019.06.032"
doi_link: "https://doi.org/10.1016/j.neuroimage.2019.06.032"
---

# A tutorial on group effective connectivity analysis, part 2: second level analysis with PEB

**Authors:** Peter Zeidman, Amirhossein Jafarian, Mohamed L Seghier, Vladimir Litvak, Hayriye Cagnan, Cathy J Price, Karl J Friston

## Abstract

This tutorial provides a worked example of using Dynamic Causal Modelling (DCM) and Parametric Empirical Bayes (PEB) to characterise inter-subject variability in neural circuitry (effective connectivity). This involves specifying a hierarchical model with two or more levels. At the first level, state space models (DCMs) are used to infer the effective connectivity that best explains a subject's neuroimaging timeseries (e.g. fMRI, MEG, EEG). Subject-specific connectivity parameters are then taken to the group level, where they are modelled using a General Linear Model (GLM) that partitions between-subject variability into designed effects and additive random effects. The ensuing (Bayesian) hierarchical model conveys both the estimated connection strengths and their uncertainty (i.e., posterior covariance) from the subject to the group level; enabling hypotheses to be tested about the commonalities and differences across subjects. This approach can also finesse parameter estimation at the subject level, by using the group-level parameters as empirical priors. We walk through this approach in detail, using data from a published fMRI experiment that characterised individual differences in hemispheric lateralization in a semantic processing task. The preliminary subject specific DCM analysis is covered in detail in a companion paper. This tutorial is accompanied by the example dataset and step-by-step instructions to reproduce the analyses.

## Article

### Introduction

Neuroimaging studies typically have a hierarchical form. At the first (within subject) level, the neural responses of individual subjects are inferred from measurements (e.g. fMRI, EEG, MEG) by specifying and fitting suitable models. The ensuing model parameters are then taken to the second (between subject) level, where the commonalities and differences across subjects are assessed. There may be further levels of the hierarchy; for example, each group of subjects may have been sampled from different populations. This naturally suggests the use of a hierarchical model that links individual subjects to the population(s) from which they were sampled. In this paper, we address the practicalities of hierarchical modelling in brain connectivity studies.

Dynamic Causal Modelling (DCM) is the predominant analysis framework for inferring effective connectivity; namely, the directed causal influences among neural populations that mediate an effect of one population on another (Friston et al., 2003). In this context, a model is a set of differential equations that describe the transformations from experimental stimulation through neural activity to observed data. The model has parameters, such as the strength of particular neural connections, which are estimated from the data using a Bayesian (probabilistic) method called Variational Laplace (Friston et al., 2007). This provides a probability density over the possible values of the parameters (e.g., connection strengths), as well as a score for the quality of the model, called the log-evidence or (negative) variational free energy.

Having inferred every subject's connectivity strengths, the next challenge is how to quantify the commonalities and differences across subjects. For example, one may wish to test for differences between a patient group and a control group, or investigate whether the dose of a drug alters certain connections, or whether there is a relationship between connection strengths and behavioural measures.

To enable these kinds of hypotheses to be tested efficiently, DCM was recently supplemented with a hierarchical model over parameters, using the Parametric Empirical Bayes (PEB) framework (Friston et al., 2016). Readers familiar with mass-univariate analysis in neuroimaging (Statistical Parametric Mapping, SPM) will be accustomed to the 'summary statistic' approach, which begins with quantifying effects at the first or within-subject level, followed by a second level analysis to test whether these effects are conserved over subjects. The PEB framework enables a similar workflow for DCM, illustrated schematically in Figure 1 in the context of the example fMRI experiment presented here. A DCM is specified for each subject and DCM parameters are estimated from the data (Figure 1, bottom). The parameters of interest are then collated and modelled at the second level using a General Linear Model (GLM), and any unexplained between-subject variability is captured by a covariance component model.

Therefore, individual differences in connection strengths are decomposed into hypothesised group-level effects, plus any unexplained random effects (RFX), illustrated in Figure 1 (top). Having estimated the group-level parameters (e.g., group-average connection strengths), hypotheses can be tested by comparing the evidence for different mixtures of these parameters -a process referred to as Bayesian model comparison. In this tutorial, we only introduce Bayesian model comparison at the point at which a hypothesis is tested. In group studies, the hypothesis is, by definition, about between subject effects (as opposed to which DCM best accounts for subject specific data). Our focus is therefore on comparing different models of between-subject effects on (condition specific changes in) within-subject connectivity. A simple alternative to using parametric empirical Bayes is to take the estimated connectivity parameters from all subjects and run classical statistics such as ANCOVA or MANCOVA. However, the PEB framework offers a number of advantages over this. As illustrated in Figure 1, estimated parameters in DCM are probability densities. Taking just the expected values (peaks) from the probability density would ignore the estimated covariance (uncertainty) of the parameters. By contrast, the PEB framework takes both the expected values and the covariance of the parameters to the group level. A useful implication is that more precise parameter estimates will have greater influence on the group-level result, so subjects with noisy data and uncertain parameter estimates will be down-weighted. Additionally, each level of the hierarchy places constraints on the level below, expressing the prior belief that it would be surprising if any individual subject had radically different connectivity than the rest of the group, beyond those sources of between-subject variability modelled explicitly. This can give improved parameter estimates at the single subject level, which could be important in settings where precise inferences about individual subjects are needed (e.g., when identifying potential biomarkers).

The PEB framework may be contrasted with an established approach for group-level modelling of effective connectivity; namely, Random Effects Bayesian Model Selection (RFX BMS), introduced in Stephan et al. (2009). With RFX BMS, multiple DCMs are specified per subject, where each DCM corresponds to one hypothesis about the network architecture. These DCMs are fitted to each subject's data. A hierarchical model is then defined, which estimates the relative probability that any randomly selected person from the population would have had their data generated by each DCM. The 'random effect' in this context is which model generated each subject's data; i.e., some subjects may have had their data generated by model 1, others by model 2, etc. This sort of random effect on models may be particularly appropriate when subjects vary in their neural architecture in terms of the presence or absence of particular connections; for example, when testing for functional dysconnections in schizophrenia (Friston, 1998). The RFX BMS method has also benefited from extensive validation (Rigoux et al., 2014).

The PEB approach differs fundamentally, in that is a hierarchical model with random effects on parameters rather than models. In other words, it assumes that all subjects have the same basic architecture but differ in terms of the strengths of connections within that architecture. Only one DCM is specified per subject and the estimated parameters are taken to the group level, where hypotheses about these between subject differences are tested. With this approach, parameters may be treated as 'fixed effects' or 'random effects' (i.e., sampled from a wider population) by setting appropriate priors on between-subject variability in the hierarchical model. Unlike the BMS RFX approach, hypothesised between-subject effects can be continuous behavioural or clinical measures (e.g., a brain lateralisation index -LI -in this study), rather than the presence or absence of connections. Also, by comparing the free energy of group-level PEB models, hypotheses can be tested in terms of different mixtures of first level effects (connections) and second level effects (covariates), affording a flexibility in the questions that can be addressed. Crucially, by only inverting one 'full' DCM per subject in the PEB approach -rather than multiple DCMs per subject -one does not run into the problem of different DCMs falling into different local optima -a particular problem for neural mass models used with electrophysiological data.

To illustrate PEB in this setting, we analysed data from a previously published fMRI study on the lateralisation of semantic processing, using DCM and PEB. The first level DCM analysis is described in the first part of the tutorial (please see companion paper), which focused on the specifics of fMRI data analysis. Here, we address the more generic issue of how to model commonalities and differences among subjects in effective connectivity at the group level, regardless of the imaging modality. After introducing the example dataset, we describe the specification of a PEB model and demonstrate testing hypotheses using Bayesian Model Reduction (BMR) -a particularly efficient form of Bayesian model selection. We conclude by illustrating how predictive validity can be assessed using cross-validation. The example dataset and a step-by-step guide to running these analyses are available from [https://github.com/pzeidman/dcm-peb-example](https://github.com/pzeidman/dcm-peb-example) .

### Notation

Vectors are denoted by lower case letters in bold italics (𝒂) and matrices by upper case letters in bold italics (𝑨). Other variables and function names are written in plain italics (𝑓). The dot symbol (⋅) on its own means multiplication and when positioned above a variable (e.g. 𝑧) denotes the derivative of a variable with respect to time. An element in row 𝑚 and column 𝑛 of matrix 𝑨 is denoted by 𝑨 𝒎𝒏 . All variables and their dimensions are listed in Table 1. To help associate methods with their implementation in the SPM software ([http://www.fil.ion.ucl.ac.uk/spm/software/](http://www.fil.ion.ucl.ac.uk/spm/software/)), MATLAB function names are provided in bold text, such as (spm_dcm_fit.m).

### Experimental design

We used data from a previously published fMRI experiment on language lateralisation with 60 subjects (Seghier et al., 2011). To recap, this experiment investigated how the left and right frontal lobes interact during semantic (relative to perceptual) processing of words. While language is typically thought to be left lateralised, the right hemisphere also responds in language tasks, and this experiment focussed on individual differences in the degree of lateralisation. At the within-subject level, it was a balanced 2x2 factorial design with factors: stimulus type (Words or Pictures) and task (Semantic or Perceptual matching). There was also a single factor at the between-subject level: Laterality Index (LI). This is a measure of functional brain asymmetry, derived from the number of activated voxels in each hemisphere in an initial SPM analysis. A positive LI (towards +1) indicated left hemisphere dominance, whereas a negative LI (towards -1) indicated right hemisphere dominance. The main question addressed by this experiment was: what neural circuitry underlies individual differences in LI?

Analysing a group connectivity study begins by identifying which effects would be expected to occur at the within-subject level, and which would be expected at the between-subject level. Typically, withinsubject effects consist of one measurement per trial, whereas between-subject effects consist of one measurement per subject. Here, the effects of words and pictures were at the within-subject level, so we included these in each subject's first level General Linear Model (GLM) and subsequent DCM, whereas LI was a between-subject measure, so we only introduced it in the second level PEB analysis. Other factors of no interest (e.g., age, gender, and handedness) were also included at the between-subjects level.

As detailed in the next section, fitting DCMs to the fMRI data provided us with estimates of parameters of interest per subject: the effects of words and pictures on the inhibitory self-connections in: 1) left ventral frontal, lvF, 2) left dorsal frontal, ldF, 3) right ventral frontal, rvF and 4) right dorsal frontal, rdF cortex.

Here, we asked which mixtures of these eight parameters best explained the commonalities across subjects, and which best explained individual differences due to LI. We hypothesised that the commonalities across subjects, and the LI differences, could be expressed in:

1. the network's response to pictures and / or words, 2. the network's response in dorsal and / or ventral regions, 3. the network's response in left and / or right hemisphere regions. These hypotheses formed independent factors in our analysis, and we will detail the specification and comparison of group level models that varied across these factors (Figure 2). We will also illustrate the comparison of group level models in a less constrained manner, using an automatic search of the hypothesis or model space. First, we will briefly reprise the first level DCM analysis, which quantified the effects of pictures and words on each connection for each subject. The red curved lines indicate inhibitory self -connections that were allowed to be modulated by the task. Models varied according to the three factors shown. Additionally, a 'null' model (not shown) was specified with no modulation to serve as a baseline. This gave rise to 3 × 3 × 3 + 1 = 28 models.

4 First level analysis: DCM Our connectivity analysis began by specifying one DCM for fMRI model for each subject (Figure 1, bottom). Here, we focussed on the subset of parameters from these models that quantified the change in each brain region's inhibitory self-connection due to words and pictures (matrix 𝑩 in the DCM neural model). These parameters had values greater than zero if there was an increase in self-inhibition due to the stimuli, and so a reduction in sensitivity to inputs from the rest of the network. They had values less than zero if there was a reduction in self-inhibition (i.e., disinhibition) due to the stimuli, thus increasing sensitivity to inputs from the network. We shall write these parameters of interest as 𝜽 𝒊 (𝟏) for subject 𝑖,

where the superscript number 1 indicates the first level of analysis.

We then inverted each subject's DCM. This involves finding the (posterior density over) parameters that maximises a score for the model, called (negative) variational free energy 𝐹 (1) . This approximates (a lower bound on) the log model evidence ln 𝑝(𝒀 𝒊 |𝑚), which is the log of the probability of having observed the data 𝒀 𝒊 given the model 𝑚. In short, Bayesian model inversion provides an estimate of log evidence and a multivariate normal probability density over the parameters:

$$
𝑝(𝜽 𝒊 (𝟏) |𝒀 𝒊 ) ∼ 𝑁(𝝁 𝒊 , 𝚺 𝒊 )
$$

1.

where 𝝁 𝒊 is a vector of the expected values of the parameters (e.g., the connection strengths) and 𝚺 𝒊 is their posterior covariance matrix. Elements on the leading diagonal of 𝚺 𝒊 are the posterior variance (uncertainty) of each parameter and the off-diagonal elements are their corresponding covariance.

The estimation scheme, called variational Laplace (Friston et al., 2007), tunes the parameters (e.g. connection strengths) with the objective of making the predicted neuroimaging timeseries match the observed timeseries as closely as possible (maximising accuracy), while penalizing movement of the parameters away from their prior values (minimizing complexity). The ideal compromise between accuracy and complexity maximises the free energy 𝐹 (1) . However, this process inherently involves uncertainty: multiple settings of the parameters could provide similarly good explanations for the data.

Furthermore, there will typically be some collinearity between the parameters, meaning their effect on the predicted timeseries cannot be disambiguated. DCM quantifies this uncertainty by returning a full probability density over the parameters -both their expected values and covariance -as defined in Equation 1.

Having inverted each subject's DCM, we ran a PEB analysis (spm_dcm_peb.m). The first step is to collate the parameter estimates of interest from all subjects 𝜽 (𝟏) . There were two quantities from each subject:

the expected values the parameters 𝝁 (𝟏) = [𝝁 𝟏 (𝟏) , … , 𝝁 𝑵 (𝟏) ] 𝑇 and their covariance matrices 𝚺 (𝟏) = (𝚺 𝟏 (𝟏) , … , 𝚺 𝐍 (𝟏) ). By only taking parameters to the group level that are needed to test hypotheses, we can ensure an efficient testing of model's or hypotheses about group effects. For example, a priori, we expect laterality to effect differences in neuronal coupling -but not haemodynamics. This means evidence for an effect of lateralisation from neuronal parameters may be confounded by including haemodynamic parameters; especially in the presence of collinearity or conditional dependence. Effectively, parameters not included in the group level analysis (e.g. related to haemodynamics), are treated as fixed effectsmeaning they are not treated as if they are sampled from a wider population -and are therefore released from the constraint of being concentrated around some group mean.

5 Second level analysis: Parametric Empirical Bayes (PEB)

### Theory

In this section, we offer a brief overview of the theory behind the PEB framework, before illustrating its application to the example dataset. The framework specifies a hierarchical statistical model of connectivity parameters:

$$
𝜽 (𝟐) = 𝜼 + 𝝐 (𝟑) 𝜽 (𝟏) = 𝐗𝛉 (𝟐) + 𝝐 (𝟐) 𝒚 𝒊 = Γ i (𝜽 𝒊 (𝟏) ) + 𝐗 𝟎 𝛃 𝐢 + 𝝐 𝒊 (𝟏)
$$

### 2.

Starting with the last line of Equation 2, the observed neuroimaging data 𝐲 𝐢 for subject 𝑖 are modelled as having been generated by a DCM (or by any nonlinear model) -denoted by Γ i -with parameters 𝜽 𝒊 (𝟏) .

Any known uninteresting effects, such as the mean of the signal, are modelled by a GLM with design matrix 𝐗 𝟎 and parameters 𝛃 𝐢 . The observation noise is modelled as residuals 𝝐 𝒊 (𝟏) . The second line of Equation 2is the second level of the PEB model. It says that the vector of all subjects' neural parameters 𝜽 (𝟏) , ordered by subject and then by parameter, can be described by a GLM with design matrix 𝑿 and group-level parameters 𝜽 (𝟐) .

The group-level design matrix 𝑿 encodes the hypothesised sources of variation across subjects, with one column for each experimental effect (called regressors or covariates). For every column in the design matrix there is a corresponding entry in parameter vector 𝜽 (𝟐) which is estimated from the data. Each of these parameters is the group-level effect of one covariate (e.g. LI, handedness or gender) on one connection. Any differences between subjects not captured by this model are defined as zero-mean (I.I.D.) additive noise 𝝐 (𝟐) . These are the random effects (RFX). In other words, from the point of view of a generative model, to generate a single subject's data, one would first sample a parameter vector from the prior distribution (level 3), and add a random effect for this subject (level 2). Finally, one would generate data using the DCM and add some observation noise (level 1). More levels could be added to the hierarchy; for example, to model nested groups of subjects. However, Equation 2 stops at two levels and specifies that parameters 𝜽 (𝟐) would have fixed prior expected value 𝜼 and residuals 𝝐 (𝟑) , expressed in the first line of Equation 2. In summary, this hierarchical model partitions the variability in connectivity parameters across subjects into hypothesized group-level effects 𝑿𝜽 (𝟐) and uninteresting betweensubject variability 𝝐 (𝟐) .

To turn this into a statistical (i.e. probabilistic) model, we first define the probability density over the error terms:

$$
𝝐 𝒊 (𝟏) ~𝑁(𝟎, 𝚺 𝒊 (𝟏) ) 𝝐 (𝟐) ~𝑁(𝟎, 𝚺 (𝟐) ) 𝝐 (𝟑) ~𝑁(𝟎, 𝚺 (𝟑) )
$$

### 3.

Where the covariance matrices 𝚺 𝒊 (𝟏) , 𝚺 (𝟐) and 𝚺 (𝟑) are I.I.D. and define the zero-mean additive noise at each level of the hierarchy. The model can then be written in terms of probability densities:

$$
P(𝐘, 𝛉 (𝟏) , 𝛉 (𝟐) ) = ∑ ln 𝑝(𝒚 𝒊 |𝜽 (𝟏) ) ⏟ 1st level + 𝑖 ln 𝑝(𝜽 (𝟏) |𝜽 (𝟐) ) ⏟ 2nd level + ln 𝑝(𝜽 (𝟐) ) ⏟ Group priors 𝑝(𝜽 (𝟐) ) = 𝑁(𝜼, 𝚺 (𝟑) ) 𝑝(𝜽 (𝟏) |𝜽 (𝟐) ) = 𝑁(𝐗𝛉 (𝟐) , 𝚺 (𝟐) ) 𝑝(𝒚 𝒊 |𝜽 𝒊 (𝟏) ) = 𝑁(Γ i (𝜽 𝒊 (𝟏) ), 𝚺 𝐢 (𝟏) )
$$

### 4.

Equation 4 specifies the joint probability of all three quantities of interest; namely, data from all subjects 𝒀, the DCM parameters of all subjects 𝜽 (𝟏) and the group-level parameters 𝜽 (𝟐) . The last equality states that the timeseries for subject 𝑖 is generated by their DCM, with covariance (uncertainty) determined by their observation noise. The penultimate equality links the neural parameters of the individual subjects to group-level effects, and the second equality defines the priors on the group-level parameters. Each level acts as a constraint on the level below -meaning that group level parameters constrain the estimates of the individual subjects.

Configuring the PEB model for an experiment only requires specifying the second level design matrix 𝑿, detailed in the next section. The software provides default prior probability densities for the betweensubject variability 𝚺 (𝟐) and the second level neural parameters 𝜽 (𝟐) . In brief, the priors used for inverting subject-specific DCMs are used as the prior variance around the group mean, while random effects at the between subject level are set to 1/16 of this variance. This assumes that people only acquire data from multiple subjects when the random effects from subject to subject are less than (i.e., have a quarter of the standard deviation) the range of values that one expects a priori. For details, please see Appendix 1: PEB connectivity priors specification and Appendix 2: PEB random effects specification.

### PEB: Design matrix specification

The group-level design matrix 𝑿 defines the hypotheses about between-subject variability. It is specified An important decision -when preparing the between-subjects design matrix -is whether to mean-centre regressors which follow the (first) constant term. If they are mean-centred, then the first regressor (the column of ones) would correspond to the mean (changes in) connectivity over subjects, and the between-subject effects would add to or subtract from this. If they were not mean-centred, then the first regressor would correspond to the baseline or intercept of the model. Here, we mean-centred, endowing the first regressor with the interpretation of the group mean connectivity.

The within-subjects design matrix (Figure 3, middle) defines which DCM connectivity parameters can receive between-subject effects (via setting each element on the leading diagonal to 1 or 0). We wanted all between-subjects effects to have the potential to influence all DCM parameters of interest, so we set this to be the identity matrix (ones on the leading diagonal, zeros elsewhere). Here, this corresponds to the effects of pictures on each of the four regions, followed by the effects of words on each of the four regions. The two parts of the design matrix are combined by the software (spm_dcm_peb.m) according to:

$$
𝑿 = 𝑿 𝑩 ⊗ 𝑿 𝑾
$$

### 5.

Where ⊗ is the Kronecker tensor product, which replicates matrix 𝑿 𝑾 for each element of 𝑿 𝑩 . This is a subtle aspect of PEB that makes things slightly more complicated than simply modelling experimental effects on some response variable. Here, we have to specify what the experimental (between-subject) effects actually acts upon; namely, which (within-subject) parameters. For example, the effect of laterality may be expressed in all connectivity parameters -or just one parameter. By default, the software assumes that every experimental (between-subject) effect can be expressed on every (withinsubject) parameter.

A part of the resulting design matrix 𝑿 is shown in Figure Middle: the within-subjects design matrix, where the diagonal encodes which DCM parameters receive group-level effects. This was set to the identity matrix to include all between-subject effects on all DCM parameters. Right: The resulting design matrix, computed according to Equation 5. Each row corresponds to one DCM parameter from one subject and each column corresponds to one group-level effect (e.g. gender) on one DCM parameter. For display purposes only, the regressors were z-scored and thresholded to produce colours in a consistent range.

### PEB: Model estimation

Having specified the design matrix one can now invert the PEB model, which furnishes two useful quantities: the estimated group-level parameters and the group-level free energy. The parameter estimates correspond to a multivariate Gaussian density:

$$
𝑝(𝜽 (𝟐) |𝒀)~𝑁(𝒎 𝜽 (𝟐) , 𝐒 𝜽 (𝟐) )
$$

### 6.

Where vector 𝒎 𝜽 (𝟐) are the estimated betas or weights on the covariates in the design matrix 𝑿 and the covariance matrix 𝐒 𝜽 (𝟐) specifies uncertainty over these weights. (This should not be confused with 𝚺 (𝟐) in Equation 3, which specifies the between-subject variability.)

Figure 4 (left) shows the estimated second level parameters pertaining to the effects of interest; namely, the group average and the effect of LI (spm_dcm_peb_review.m). The heights of the bars are 𝒎 𝜽 (𝟐) in Equation 6and the error bars were computed from the leading diagonal of covariance matrix 𝐒 𝜽 (𝟐) .

Parameters 1-8 are the commonalities (group average connectivity parameters) across all subjects and parameters 9-16 are the differences in connectivity due to LI score. Each parameter quantifies the change in an inhibitory self-connection due to words or pictures.

To focus on a specific example -which will be relevant to the analyses which follow -consider the DCM parameter quantifying the effect of words on the inhibitory self-connection of region rdF. This was represented by two PEB GLM parameters, indicated in Figure 4 (left) with dashed lines. Parameter number eight is the average effect of words on rdF across subjects and parameter number 16 is the difference in this effect between subjects due to LI. From this plot, we can see that words increased region rdF's inhibitory self-connection. The effect size was 0.41 in the units of the underlying DCM.

Parameter number 16 shows that the effect of words on rdF also correlated positively with LI score. The effect size was 1.79, meaning that the contribution of LI was to increase the rdF self-connection by 1.79 times the LI score. Note that these are just unstandardized effects sizes; to formally test hypotheses about where laterality effects are manifest, model comparisons are required, which we will return to shortly. Figure 4 (right) shows the estimated between-subject variability (i.e., random effects) of the eight DCM connectivity parameters, corresponding to the leading diagonal of matrix 𝚺 (𝟐) in Equation 3. Inversion of the full PEB model also returned a score for its quality -the (negative) variational free energy 𝐹 (2) -which approximates the log model evidence:

$$
𝐹 (2) ≈ ln 𝑝(𝒀|𝑚)
$$

### 7.

This is the log of the probability of observing the neuroimaging data (from all subjects) given the entire hierarchical model 𝑚. Note there is a distinction between the free energy at the first level (relating to individual subjects' DCMs) and the second level (relating to the entire group and our model of between subject effects). At the first level, the free energy of a DCM is its accuracy minus its complexity; where complexity is the difference (KL-divergence) between the estimated parameters and the priors. At the second level, the free energy is the sum of all subjects' DCMs accuracies, minus the complexity induced by fitting the DCMs and the second-level GLM (see Equation 10 of Friston et al. (2016)). By comparing the free energy of PEB models -with different sets of GLM parameters switched on and off -and selecting the PEB models with the greatest free energy, one can now find the optimal explanation for the dataset as a whole.

### Inference: Comparing reduced PEB models

Having estimated the parameters 𝜽 (𝟐) of the group-level GLM, we next test hypotheses, finding out whether there is an effect of laterality and, if so, where it is expressed. In the PEB framework, this is done by comparing the evidence for reduced GLMs that have certain combinations of parameters 'switched off' (fixed at their prior expectation of zero). Comparing full and reduced models in this way is conceptually similar to performing an F-test in classical statistics. In practice, the evidence and parameters of the reduced models can be derived analytically from the full model in a matter of milliseconds, using a procedure referred to as Bayesian Model Reduction (BMR, see Appendix 3: Bayesian

### Model Comparison and Reduction).

We defined a set of candidate models to identify the best explanation for the commonalities across subjects and the best explanation for the LI differences, in terms of the three experimental factors defined above (Figure 2). Each factor had three levels, plus a null hypothesis, necessitating 3 × 3 × 3 + 1 = 28 candidate models to evaluate all combinations of the factors, shown schematically in Figure 5A.

This is referred to as a factorial model space, because each of the three factors can be imagined as an axis on a graph, with each of the models situated somewhere in the space formed by those axes.

We asked which of the 28 models (patterns of switched on / switched off parameters) was the best explanation for the commonalities across subjects and which was the best explanation for the LI differences. This meant comparing the evidence for a total of 28 × 28 = 784 reduced GLMs (spm_dcm_peb_bmc.m). Figure 5B shows the resulting matrix 𝑷 of posterior probabilities, where element 𝑃 𝑖,𝑗 is the probability of the GLM that had its commonalities parameters configured according to model 𝑖 and its LI parameters configured according to model 𝑗. It is clear from Figure 5B that one GLM stood out (56% posterior probability). Its commonalities parameters were deployed according to model 4 and its LI parameters were deployed according to model 15. This result is shown more clearly by marginalising (summing) over the columns and rows and re-normalising, to give the probability for each model of the commonalities (Figure 5C) and LI differences (Figure 5D). Model 4, which was the best explanation for the commonalities across subjects, had modulation by words and pictures in dorsal regions (Figure 5E). Model 15, which was the best explanation for the differences across subjects due to LI, had words specifically modulating the self-connection of rdF (Figure 5F).

Despite the relatively strong probability for these two models, no single model could be described as an overall winner (> 95% probability), which is unsurprising given the large number of models. To summarise the parameters across all models, we computed the Bayesian Model Average (BMA). This is the average of the parameters from different models, weighted by the models' posterior probabilities (Hoeting et al., 1999;Penny et al., 2006). The averaged parameters are shown in Figure 5G and the values are listed in Table 2. To focus our analysis on just those parameters that had the greatest evidence of being non-zero, we thresholded the BMA to only include parameters that had a 95% posterior probability of being present vs absent (this thresholding based on the free energy is detailed in Appendix 3). As illustrated in Figure 5H, in common across subjects, pictures increased self-inhibition in region ldF and dis-inhibited rdF; shifting the balance of activation towards the right hemisphere with no differences across subjects due to LI score. By contrast, words increased self-inhibition in rdF, which was further increased in subjects with more positive LI scores; i.e. with greater left-lateralisation of brain responses. We may conclude, therefore, that individual differences in LI score could be explained by differences in the gain or excitability of region rdF, when presented with words. Average (BMA) of the parameters over all models. H. The BMA thresholded at posterior probability > 95% for clarity. The schematic illustrates the parameters which survived thresholding. P=Pictures, W=Words, LI=Laterality Index

### Inference: family analysis

In the model comparison above, there were three factors with three levels each, plus a 'null' model, giving 3 × 3 × 3 + 1 = 28 models of the commonalities across subjects and 28 models of the LI differences, thus 28 × 28 = 784 candidate models in total. Rather than conclude the analysis by plotting 784 values, it is clearer to provide a single statistic for each of the three factors. To do this, we grouped the 784 models into 'families' according to each of the experimental factors and compared the pooled evidence of each family (Penny et al., 2010). The results, computed using spm_dcm_peb_bmc_fam.m, are shown in Figure 6 and are described in the sections which follow.

Figure 6 Family-wise analyses for each of three experimental factors (F1-3). Each plot is a separate analysis with the same 784 PEB models grouped into different families. The families are illustrated in Figure 2 (additionally, family 4 was added to each analysis, containing just the null model with no modulation by words or pictures). For each plot, element 𝑃(𝑚, 𝑛) represents the pooled probability for models in which the commonalities parameters were set according to family 𝑚 and the Laterality Index parameters were set according to family 𝑛. For example, for Factor 1, element 𝑃(1,2) is the pooled probability for all models with commonalities parameters set according to family 1 (pictures and words modulating connections) and Laterality Index parameters set according to family 2 (only words modulating connections).

5.5.1 Factor 1: Was the network modulated by whether the stimuli were words and / or pictures?

We grouped the 784 GLMs into four families according to the Task factor (see Figure 2), plus the null model with no modulation. For example, family 1 included all models that had both pictures and words modulating the network. The evidence for the models within each family was pooled, and the families were compared under the prior that each family was equally likely. There was 86% probability that model 1 (pictures and words both modulating) was the best explanation for the commonalities and that model 2 (only words) was the best model for LI differences. Therefore, we found that the frontal network was modulated by words and pictures, but LI differences were specifically explained by the response to words.

### Factor 2: Did the stimuli modulate dorsal and / or ventral regions?

We next grouped the same 784 models into families defined by factor 2 (dorsal vs ventral). The probability that family 2 (dorsal regions) best explained both the commonalties and the laterality differences was 69%. The second best model, with 20% probability, had family 1 (both dorsal and ventral regions) for the commonalities. We can conclude that task effects were mainly expressed in the dorsal regions, and the effect of LI was specific to dorsal regions.

### 5.5.3

Factor 3: Did the stimuli modulate left and / or right hemisphere?

Finally, we organised the same models according to factor 3. There was 84% probability that family 1 (both left and right regions) were modulated by words and pictures, whereas family 3 (right hemisphere) was the best explanation for differences due to LI. Therefore, differences in hemispheric asymmetry across subjects could be explained specifically by differences in the right hemisphere.

### Interim summary: Hypothesis-based analyses

To summarise the analyses so far, we first estimated a single DCM for each subject with all DCM parameters of interest switched on. We then formed a 'full' second level GLM with parameters representing the group average connection strengths (commonalities), the differences between subjects due to LI, and covariates of no interest (handedness, age and gender). We then compared 784 reduced versions of this GLM with different combinations of parameters -representing the commonalities and laterality differences across subjects -switched off. This provided free energy scores quantifying the evidence for each candidate model. By creating families of reduced GLMs -and pooling their evidencewe were able to address the effect of between-subject factors on within-subject parameters (i.e., condition specific changes in connectivity).

### Inference: Search over reduced PEB models

In the analyses above, large numbers of pre-defined models were compared (in seconds) using a technology called Bayesian Model Reduction (BMR). If there were no strong hypotheses about betweensubject effects on connectivity, and the objective was simply to 'prune' any GLM parameters that did not contribute to the model evidence, BMR can be used to automatically search over reduced models. This more exploratory approach is conducted under the assumption that all reduced models are equally probable a priori, and thus the 'full' model only contains parameters that are biologically plausible.

For this experiment, the GLM contained 40 parameters in total (five between subject effects on eight DCM parameters -Figure 3, right) and the objective was to find the best reduced GLM with certain parameters switched off. Evaluating all possible reduced GLMs would require evaluating 2 40 = 1.099 × 10 12 models, which is not possible in a reasonable amount of time. Therefore, to reduce the computational demand, an automatic search procedure is used (spm_dcm_peb_bmc.m), originally referred to as 'post-hoc' DCM analysis (Friston and Penny, 2011;Rosa et al., 2012). This procedure compares the evidence for reduced models using Bayesian Model Reduction, iteratively discarding parameters that do not contribute to model evidence. The iterative procedure stops when discarding any parameter starts to decrease model evidence. Technically, this is known as a greedy search and allows thousands of models to be compared quickly and efficiently.

A Bayesian Model Average (BMA) is then calculated over the 256 models from the final iteration of the greedy search, and the result for our data is shown in Figure 7. The middle and right plots show the parameters with a posterior probability of being non-zero greater than 0.95. It is clear that the estimated response to words and the difference in the response to words due to LI were remarkably similar to the analysis above; however, in this illustrative analysis we did not have to declare any specific a priori models. The estimated response to pictures was slightly different, effecting rvF rather than rdF. If this difference was of experimental interest, these two explanations could be compared in terms of their free energy and the relative probability of each explanation quantified. Posterior parameter estimates based on the BMA. Only parameters relating to commonalities and Laterality Index are shown. Middle: Thresholded BMA, where parameters with probability greater than 95% of being present vs. absent were retained. Each parameter's individual probability was assessed by comparing the evidence for all models (from the final iteration of a greedy search) which had the parameter switched on, versus all models which had the parameter switched off.

### Right:

The schematic shows effects of Pictures (P), Words (W) and Laterality Index (LI).

### Inference: Network structure

Although our hypotheses were about changes in effective connectivity due to words and pictures (parameter matrix 𝑩 from the DCM neural model), it is useful to present these results in the context of the average effective connectivity across experimental conditions (parameter matrix 𝑨). This is because the 𝑩 parameters encode the deviation from the average connection strengths 𝑨 for each experimental condition. To bring these parameters to the group level, we specified and estimated a separate PEB model for the average connectivity 𝑨, and performed an automatic search over reduced models. While these analyses could have been done in the same PEB model, including a large number of parameters can

### Analysis summary

The above analyses characterised the effective connectivity underlying individual differences in lateralisation, in the context of a semantic processing task. We asked whether the commonalities and LI differences across subjects were expressed in condition specific changes in connectivity due to picture and / or word stimuli, in dorsal and / or ventral regions, and in left and / or right hemispheres (Figure 2).

Comparisons of PEB models showed that in common across subjects, the frontal network was modulated by pictures and words, in dorsal regions of both hemispheres (Figure 6). The parameters revealed a double dissociation between picture and word stimuli: pictures inhibited responses in region ldF, whereas words inhibited responses in rdF (Figure 5H). Differences between subjects -due to LI score -were specifically expressed in the response to words in the dorsal region of the right hemisphere (Figure 5H and Figure 6). This effect was positive, meaning that having a higher LI score (being more left lateralized) was associated with greater inhibition of region rdF. Cross-validation showed that this effect was sufficiently large to predict left-out subjects' LI.

### Discussion

We have illustrated an empirical (i.e. hierarchical) Bayesian procedure for conducting group connectivity analyses, using DCM and PEB. This begins with a first level analysis, modelling within-subject effects using neural models (DCMs). The connectivity parameters of interest are then taken to a second level analysis, where they are modelled using a Bayesian GLM. Hypotheses are tested by comparing the evidence for the full GLM against reduced GLMs, where certain parameters are switched off (i.e., fixed at zero). Finally, the predictive validity of the model parameters is assessed using cross-validation.

The PEB framework (Friston et al., 2016) introduced hierarchical modelling of neural parameters to DCM, linking individual subjects to the group level. This has so far proved useful for modelling fMRI data (Dijkstra et al., 2017;Park et al., 2017;Jung et al., 2018;Zhou et al., 2018a;Zhou et al., 2018b) and MEG / EEG / LFP data (Pinotsis et al., 2016;Fardo et al., 2017;Papadopoulou et al., 2017;Penny et al., 2018). It has been validated in terms of reproducibility in the context of ERP data (Litvak et al., 2015) and -going forward -will benefit from further validation to assess the suitability of certain priors in novel applications. While this study has demonstrated the main features of the framework, there are others we did not cover for brevity. For instance, to pull subjects' parameter estimates out of local minima, the first level model estimation can be re-initialized multiple times, using the group-level posteriors from the PEB model as empirical priors for each subject (Friston et al., 2015). This may be particularly useful where highly non-linear DCMs are in play. Furthermore, PEB analyses do not need to be limited to two levels. In a recent study investigating changes in the motor system following thalamic surgery for tremor, resting state fMRI data from multiple time points were modelled using separate DCMs (Park et al., 2017). The DCM parameters from each time point were collated into a subject-specific PEB model, forming the second level of the hierarchy. The second level parameters were then taken up to the group level, modelled using a third-level GLM, to capture commonalities and differences among subjects. By using this PEB-of-PEBs approach, the deep hierarchies implicit in certain kinds of experimental designs can be modelled explicitly.

Here, we presented two methods for testing hypotheses at the group level -either designing a set of models / families explicitly, or automatically searching over potentially thousands of reduced models to 'prune' parameters that did not contribute to model evidence. While the two approaches gave similar results on the dataset presented here, this is not guaranteed to be the case generally, and there are disadvantages to using an automatic (greedy) search. The large number of possible models means the search cannot usually be exhaustive, and so a better solution may be found by a well thought-out set of models. Furthermore, an automatic model search introduces the temptation to construct post-hoc explanations for the surviving parameters. Given the number of possible reduced models, one might emphasise the utility of a priori hypotheses when using Bayesian model reduction.

Specifying the PEB model in this study involved setting the between-subjects design matrix a priori. A complementary application of hierarchical modelling would be to discover group membership; i.e., to perform unsupervised classification or clustering of subjects based on their connectivity. A recently developed approach for this combines DCM with finite mixture models in a single hierarchical model (Raman et al., 2016). A complementary approach is possible with the PEB scheme, by searching over candidate group assignments using Bayesian Model Reduction (BMR). It would be interesting to compare this against sampling approaches, which are generally slower but constitute the gold standard in terms of robustness.

Future studies will be able to evaluate other advantages of the PEB approach. For instance, we would expect parameters from outlier subjects to be suppressed by the constraints placed upon them by grouplevel empirical priors. Additionally, estimating a single 'full' DCM for each subject may offer additional benefit: we speculate that a 'full' model with all parameters in play will typically engender a 'smoother' free energy landscape than reduced models with fewer parameters. In other words, having a high dimensional parameter space can, counterintuitively, ensure more robust convergence; in the sense that there are more opportunities to escape from local minima in high dimensional parameter spaces. This may be particularly prescient for electrophysiological DCMs, where the models are more non-linear. To get started with the PEB framework, we refer readers to the illustrated step-by-step guide and example data accompanying this article at [https://github.com/pzeidman/dcm-peb-example](https://github.com/pzeidman/dcm-peb-example).

9

Tables

### Appendix 1: PEB connectivity priors specification

In the PEB framework, the first-level models have priors defined by a multivariate normal density 𝑝(𝜽 (𝟏) ) = 𝑁(𝝁 𝟎 (𝟏) , 𝚺 𝟎 (𝟏) ), which are the same for each subject. The second-level model is a Bayesian GLM with parameters 𝜽 (𝟐) . For convenience, the priors on these parameters 𝑝(𝜽 (𝟐) ) are derived from the first level priors. By default, the second level priors are identical to those of the first level, except the prior variance is adjusted based on the scaling of the design matrix 𝑿. The norm of the columns of betweensubjects design matrix 𝑿 𝑩 is calculated as follows:

𝐿 = 𝑁 SS(𝑿 𝑩 )

### 8.

Where function SS is the sum-of-squares and 𝑁 is the number of subjects. The second level prior is defined according to:

𝑝(𝜽 (𝟐) ) = 𝑁(𝜼, 𝚺 (𝟑) ) 𝛈 = 𝛍 𝟎 (𝟏) 𝚺 (𝟑) = 𝐿 ⊗ 𝚺 𝟎 (𝟏) 𝛼

### 9.

This specification has the effect of scaling the prior variance of all second level parameters relating to a particular covariate by the norm of that covariate. Here, we set the fixed parameter 𝛼 to one, meaning that we expected the effect sizes at the second level to be the same as the first level (aside from the scaling).

### Appendix 2: PEB random effects specification

Any differences between subjects not captured by the second-level Bayesian GLM are defined as additive noise or random effects (RFX) 𝝐 (𝟐) :

$$
𝝐 (𝟐) ~𝑁(𝟎, 𝚺 (𝟐) ) 𝚷 (𝟐) = 𝚺 (𝟐) -1 = 𝑰 𝑺 ⊗ (𝑸 𝟎 + ∑ 𝑒 -𝛾 𝑗 𝑸 𝐣 𝑗 )
$$

10.

This is zero-mean additive noise with precision matrix (inverse of the covariance matrix) 𝚷 (𝟐) . The second line of Equation 10 (𝑸 𝒋 ) 𝑗,𝑗 = ( 𝑣 𝑗 𝛽 ) -1 = 𝛽 𝑣 𝑗

### 11.

Where 𝑣 𝑗 is the prior variance of any single subject's DCM parameter 𝑗 and fixed parameter 𝛽 = 16. This equation says that we expect the between-subject variance to be smaller than the within-subject effect size; i.e. the expected between-subject standard deviation is a quarter of the prior standard deviation of the corresponding parameter. This means that the default between-subject precision for each parameter encoded on the leading diagonal of 𝑸 is 16/1 = 16. 12.

In practice, the model evidence 𝑝(𝑦|𝑚) cannot be computed exactly. In the DCM / PEB framework it is approximated by the (negative) variational free energy, which to recapitulate Equation 7 is:

$$
𝐹 ≈ ln 𝑝(𝑦|𝑚)
$$

### 13.

Having computed the free energy for two models 𝐹 1 and 𝐹 2 , it is usually more convenient to work with the log of the Bayes factor:

$$
ln 𝐵𝐹 1 = 𝐹 1 -𝐹 2 14.
$$

This follows because division becomes subtraction when the values are logs. Sometimes the log Bayes factor is reported directly, or alternatively it can be expressed as the posterior probability for one model over another. This is given by Bayes rule under equal priors for each model:

𝑝(𝑚 1 |𝑦) = 𝑝(𝑦|𝑚 1 ) 𝑝(𝑦) = 𝑝(𝑦|𝑚 1 ) 𝑝(𝑦|𝑚 1 ) + 𝑝(𝑦|𝑚 2 ) = 1 1 + 𝑝(𝑦|𝑚 2 ) 𝑝(𝑦|𝑚 1 ) = 1 1 + 𝐵𝐹 2 = 1 1 + exp(ln 𝐵𝐹 2 ) = 1 1 + exp(-ln 𝐵𝐹 1 )

### 15.

The final line is simply a sigmoid function of the log Bayes factor. For example, a Bayes factor of 20 in favour of model 1 (20 times greater evidence for model 1 than model 2) is the same as a log Bayes factor of ln 20 = 3, which is equivalent to posterior probability 𝑝(𝑚 1 |𝑦) = 0.95. This value is typically used as the threshold for 'strong evidence' in favour of model 1 (Kass and Raftery, 1995). This approach can easily be generalized to the case where there are more than two models, by computing the log Bayes factor of each model relative to the model with the lowest evidence.

Bayesian model comparison is predicated on computing the free energy for each model. In the setting where a 'full' model has been estimated, with all parameters of interest informed by the data, Bayesian Model Reduction (BMR) enables the free energy and parameters for 'reduced' models to be computed analytically under certain mild assumptions (Friston and Penny, 2011;Friston et al., 2016). The difference between a full and a reduced model is the priors: for example, in a reduced model, a certain subset of connections may be switched off (i.e., fixed at zero). This enables large numbers of models to be evaluated in seconds. BMR is used extensively in the PEB framework (spm_log_evidence_reduce.m), for example to search over potentially thousands of reduced models.

One application of BMR -used in this paper -was to threshold the parameters of a PEB model based on the free energy (e.g. Figure 5H). This involved, for each parameter 𝑗, performing a Bayesian model comparison of the PEB model with parameter 𝑗 'switched on' (free to vary) versus the equivalent PEB model with parameter 𝑗 'switched off' (fixed at its prior expectation of zero). The difference in evidence can then be converted to a posterior probability using Equation 15 -and it is common to focus discussion on the parameters that exceed a certain posterior probability threshold. The advantage of thresholding using this approach -rather than just selecting parameters that have marginal posteriors (error bars) that deviate from zero -is that the full covariance of the parameters is considered when computing a difference in free energy. A proper assessment is therefore made as to whether the parameter contributed to model evidence.

> 1 Figure 1 . Figure 1. The two-level Parameter Empirical Bayes (PEB) model used in our analysis. At the first level (bottom of the figure), a forward model (DCM) describes how neural activity causes the fMRI timeseries of each subject 𝑖 = 1 … 𝑁. The parameters from the neural part of the model are taken to the group level (upper part of the figure), where they are modelled as a linear combination of a group mean, a group difference due to laterality index, covariates of no interest (not shown) and random effects (RFX) variability. Image credits: "Brain image" by parkjisun and "CT Scan" by Vectors Market from the Noun Project.

> 2 Figure 2 Figure 2 Model space. Each picture is a network of four frontal brain regions. The grey circles in the top row of each picture are left dorsal (ldF) and right dorsal (rdF) frontal cortex, and the circles in the bottom row of each picture are left ventral (lvF) and right ventral (rvF) frontal cortex.The red curved lines indicate inhibitory self -connections that were allowed to be modulated by the task. Models varied according to the three factors shown. Additionally, a 'null' model (not shown) was specified with no modulation to serve as a baseline. This gave rise to 3 × 3 × 3 + 1 = 28 models.

> in two parts: between-subject effects 𝑿 𝑩 and within-subject effects 𝑿 𝑾 . The between-subject design matrix (Figure3, left) encodes covariates or regressors in each column, with one row per subject. The software implementation in SPM expects the first column to be ones (to model the commonalities across subjects; i.e., constant or group mean) and the second column is usually the effect of interest. Other covariates are placed in the subsequent columns. For this experiment, we included covariates encoding the group mean, LI score, handedness, gender and age. (We computed the LI score by taking the first principal component of the four different measures used in Seghier et al. (2011).)  

> 3 (right). The first eight columns encode the group mean of each connectivity parameter. Columns 9-16 encode the effect of LI on each connectivity parameter, and the remaining columns encode the effects of handedness, gender and age. The rows are ordered subject-wise, corresponding to DCM parameters of interest from subject one, then from subject two, etc.

> 3 Figure 3 Figure3The group-level design matrix 𝐗. Left: the between-subjects design matrix, with regressors (covariates) modelling the group mean, laterality index, handedness, gender and age.

> 4 Figure 4 Figure4Parameters of the group-level Bayesian General Linear Model (GLM). Left: the posterior parameter estimates, corresponding to the first 16 regressors in design matrix X. These represent the commonalities (average) across subjects (GLM parameters 1-8) and the difference in connectivity due to Laterality Index (LI, GLM parameters 9-16). The units are the same as the parameters in the underlying DCMs; i.e., unitless log scaling parameters that scale the default selfconnection strength of -0.5Hz. Dotted lines indicate parameters relating to the modulation of region rdF by words, discussed in the text. Right: the estimated between-subject variance of each connectivity parameter, after accounting for kno wn effects. Parameters have the same order in both plots: 1=Modulation (B) of lvF by pictures, 2=ldF by pictures 3=rvF by pictures, 4=rdF by pictures, 5=lvF by words, 6=ldF by words, 7=rvF by words, 8=rdF by words.

> 5 Figure 5 Figure 5 Comparison in a pre-defined model space. A. Connectivity parameters switched on (white) and off (black) in each model. See the legend of Figure 4 for the identity of each parameter. B.Joint probability of all candidate models. The model in row 𝑖 column 𝑗 had its commonalities parameters set according to model 𝑖 and its laterality index (LI) parameters set according to model 𝑗. The best model was number 4 for the commonalities and 69 for laterality differences, with 56% posterior probability. C. The same result shown in part B, summed over the columns and renormalized, to give the posterior probability for the commonalit ies across subjects. D. The same result shown in panel B, summed over the rows and re-normalized, to give the posterior probability for the models of laterality index (LI). E-F. Schematic diagrams of models 4 and 15. Curved lines are self-connections modulated by words and / or pictures. G. Bayesian Model

> 7 Figure 7 Figure 7 BMA performed on the final 256 models of an automatic parameter search. Left:Posterior parameter estimates based on the BMA. Only parameters relating to commonalities and Laterality Index are shown. Middle: Thresholded BMA, where parameters with probability greater than 95% of being present vs. absent were retained. Each parameter's individual probability was assessed by comparing the evidence for all models (from the final iteration of a greedy search) which had the parameter switched on, versus all models which had the parameter switched off. Right: The schematic shows effects of Pictures (P), Words (W) and Laterality Index (LI).

> 8 Figure 8 Figure8Leave-one-out cross validation. Left: the out-of-samples estimate of (mean-centred) Laterality Index for each subject (red line) with 95% confidence i nterval (shaded area). The black dashed line is the actual group effect. Right: The actual subject effect plotted against the expected value of the estimated subject effect.

> Figure9. Each component 𝑗 = 1 … 𝐽 is a matrix with a single non-zero entry, which for convenience is set as a function of the corresponding first level DCM parameter's variance:

> 9 Figure 9 Figure9The form of the precision components. Each component 𝑸 𝒋 has a single non-zero entry at element (𝑗, 𝑗), which is set to 16. These are scaled by the corresponding log scaling parameters 𝛾 𝑗 . See Equation10for further details.

> 12 Appendix 3: Bayesian Model Comparison and ReductionHypotheses are tested in PEB by comparing the evidence for different models, which is called Bayesian model comparison or selection (c.f. Penny, 2012). The relative evidence for model 𝑚 1 relative to model 𝑚 2 is given by the Bayes factor in favour of model 1:

> 1 Table 1 : Symbols used in this paper

> 2 Table 2 : BMA of PEB parameters: Expected values of estimated commonalities and LI differences

> 3 Table 3 : BMA of PEB parameters: Average connectivity across experimental conditions (A-matrix)

## References

- Distinct Top-down and Bottom-up Brain Connectivity During Visual Perception and Imagery NDijkstra PZeidman SOndobaka MajVan Gerven KFriston Scientific reports 7 5677 2017
- Expectation violation and attention to pain jointly modulate neural gain in somatosensory cortex FFardo RAuksztulewicz MAllen MJDietz ARoepstorff KJFriston NeuroImage 153 2017
- Post hoc Bayesian model selection KFriston WPenny NeuroImage 56 2011
- Empirical Bayes for DCM: A Group Inversion Scheme KFriston PZeidman VLitvak Front Syst Neurosci 9 164 2015
- Variational free energy and the Laplace approximation KFriston JMattout NTrujillo-Barreto JAshburner WPenny NeuroImage 34 2007
- The disconnection hypothesis KJFriston Schizophrenia research 30 1998
- Dynamic causal modelling KJFriston LHarrison WPenny NeuroImage 19 2003
- Bayesian model reduction and empirical Bayes for group (DCM) studies KJFriston VLitvak AOswal ARazi KEStephan BcmVan Wijk GZiegler PZeidman NeuroImage 128 2016
- Bayesian model averaging: a tutorial JAHoeting DMadigan AERaftery CTVolinsky Statistical science 1999
- Effective connectivity during working memory and resting states: A DCM study KJung KJFriston CPae HHChoi STak YKChoi BPark CAPark CCheong HJPark NeuroImage 169 2018
- Bayes factors REKass AERaftery J Am Stat Assoc 90 1995
- Empirical Bayes for Group (DCM) Studies: A Reproducibility Study VLitvak MGarrido PZeidman KFriston Frontiers in human neuroscience 9 670 2015
- Dynamic causal modelling of seizure activity in a rat model MPapadopoulou GCooray RRosch RMoran DMarinazzo KFriston NeuroImage 146 2017
- Hierarchical Dynamic Causal Modeling of Resting-State fMRI Reveals Longitudinal Changes in Effective Connectivity in the Motor System after HJPark CPae KFriston CJang ARazi PZeidman WSChang JWChang Thalamotomy for Essential Tremor. Front Neurol 8 346 2017
- Bayesian model selection and averaging. Statistical Parametric Mapping: The analysis of functional brain images WPenny JMattout NTrujillo-Barreto 2006 Elsevier London
- Dynamic Causal Modeling of Preclinical Autosomal-Dominant Alzheimer's Disease WPenny JIglesias-Fuster YTQuiroz FJLopera MABobes J Alzheimers Dis 2018
- Comparing dynamic causal models using AIC, BIC and free energy WDPenny NeuroImage 59 2012
- Comparing families of dynamic causal models WDPenny KEStephan JDaunizeau MJRosa KJFriston TMSchofield APLeff PLoS computational biology 6 1000709 2010
- Intersubject variability and induced gamma in the visual cortex: DCM with empirical Bayes and neural fields DAPinotsis GPerry VLitvak KDSingh KJFriston Human brain mapping 37 2016
- A hierarchical model for integrating unsupervised generative embedding and empirical Bayes SRaman LDeserno FSchlagenhauf KEStephan Journal of neuroscience methods 269 2016
- Bayesian model selection for group studiesrevisited LRigoux KEStephan KJFriston JDaunizeau NeuroImage 84 2014
- Post-hoc selection of dynamic causal models MJRosa KFriston WPenny Journal of neuroscience methods 208 2012
- Lateralization is predicted by reduced coupling from the left to right prefrontal cortex during semantic decisions on written words MLSeghier GJosse APLeff CJPrice Cerebral cortex 21 2011
- Bayesian model selection for group studies KEStephan WDPenny JDaunizeau RJMoran KJFriston NeuroImage 46 2009
- The Hierarchical Organization of the Default, Dorsal Attention and Salience Networks in Adolescents and Young Adults YZhou KJFriston PZeidman JChen SLi ARazi Cerebral cortex 28 2018
- Altered intrinsic and extrinsic connectivity in schizophrenia YZhou PZeidman SWu ARazi CChen LYang JZou GWang HWang KJFriston Neuroimage Clin 17 2018b
