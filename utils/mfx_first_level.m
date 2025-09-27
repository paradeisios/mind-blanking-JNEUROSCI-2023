%-----------------------------------------------------------------------
% Job saved on 13-Jun-2023 10:17:10 by cfg_util (rev $Rev: 7345 $)
% spm SPM - SPM12 (7771)
% cfg_basicio BasicIO - Unknown
%-----------------------------------------------------------------------

src_folder = '/data/project/mb_resp/results_with_slice/fmri/preprocess/';
out_folder = '/data/project/mb_resp/results_with_slice/fmri/mfx/';
maxcol = 26;

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
subs = {'8177';'8178';'8189';'8190';'8191';'8193';'8194';'8195';'8211';'8220';'8221';'8244';'8268';'8296';'8313';'8314';'8355';'8356';'8363';'8367';'8412';'8458';'8459';'8500';'8550';'8726';'8727';'8739';'8760';'8776';'8800'};

for kk = 1:numel(subs)
    
    sub=subs{kk};

    work_dir = fullfile(out_folder,'first_level_models',sub);
    
    mkdir(work_dir)
    
    loc   = dir(fullfile(src_folder,sub,'smooth','*','*.nii'));
    scans = spm_select('expand', fullfile(loc.folder,loc.name));

    trigs = dir(fullfile(src_folder,sub,'triggers','*.tsv'));
    trigs = fullfile(trigs.folder,trigs.name);

    t = readtable(trigs, "FileType","text",'Delimiter', '\t');
    t.onset = round(t.onset)-4;
    mb_onset   = t.onset(ismember(t.state, 'MB'));
    sens_onset = t.onset(ismember(t.state, 'Sens'));
    sind_onset = t.onset(ismember(t.state, 'SInd'));
    sdep_onset = t.onset(ismember(t.state, 'SDep'));

    realign = dir(fullfile(src_folder,sub,'realign','*','*.txt'));
    realign = fullfile(realign.folder,realign.name);

    p = readtable(realign);

    outlier = dir(fullfile(src_folder,sub,'art','*','*.txt'));
    outlier = fullfile(outlier.folder,outlier.name);

    o = readtable(outlier);

    out = zeros(size(scans,1),26);
    
    if ~isempty(o)
        for jj = 1:numel(o.Var1)
            out(o.Var1(jj)+1,jj) = 1;
        end
    end

    matlabbatch = {};

    matlabbatch{1}.spm.stats.fmri_spec.dir = {work_dir};
    matlabbatch{1}.spm.stats.fmri_spec.timing.units = 'scans';
    matlabbatch{1}.spm.stats.fmri_spec.timing.RT = 2.04;
    matlabbatch{1}.spm.stats.fmri_spec.timing.fmri_t = 16;
    matlabbatch{1}.spm.stats.fmri_spec.timing.fmri_t0 = 8;
    matlabbatch{1}.spm.stats.fmri_spec.sess.scans = cellstr(scans);
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).name = 'MB';
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).onset = mb_onset;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).duration = 5;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).tmod = 0;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).pmod = struct('name', {}, 'param', {}, 'poly', {});
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(1).orth = 1;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).name = 'SInd';
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).onset = sind_onset;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).duration = 5;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).tmod = 0;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).pmod = struct('name', {}, 'param', {}, 'poly', {});
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(2).orth = 1;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).name = 'SDep';
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).onset = sdep_onset;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).duration = 5;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).tmod = 0;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).pmod = struct('name', {}, 'param', {}, 'poly', {});
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(3).orth = 1;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).name = 'Sens';
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).onset = sens_onset;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).duration = 5;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).tmod = 0;
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).pmod = struct('name', {}, 'param', {}, 'poly', {});
    matlabbatch{1}.spm.stats.fmri_spec.sess.cond(4).orth = 1;
    matlabbatch{1}.spm.stats.fmri_spec.sess.multi = {''};

    for ii = 1:size(p,2)

        matlabbatch{1}.spm.stats.fmri_spec.sess.regress(ii).name = sprintf('R(%d)',ii);
        matlabbatch{1}.spm.stats.fmri_spec.sess.regress(ii).val  = p{:,ii};
    end

    for ii = 1:maxcol

        matlabbatch{1}.spm.stats.fmri_spec.sess.regress(ii+6).name = sprintf('O(%d)',ii);
        matlabbatch{1}.spm.stats.fmri_spec.sess.regress(ii+6).val  = out(:,ii);
    end

    matlabbatch{1}.spm.stats.fmri_spec.sess.multi_reg = {''};
    matlabbatch{1}.spm.stats.fmri_spec.sess.hpf = 128;
    matlabbatch{1}.spm.stats.fmri_spec.fact = struct('name', {}, 'levels', {});
    matlabbatch{1}.spm.stats.fmri_spec.bases.hrf.derivs = [0 0];
    matlabbatch{1}.spm.stats.fmri_spec.volt = 1;
    matlabbatch{1}.spm.stats.fmri_spec.global = 'None';
    matlabbatch{1}.spm.stats.fmri_spec.mthresh = 0.8;
    matlabbatch{1}.spm.stats.fmri_spec.mask = {''};
    matlabbatch{1}.spm.stats.fmri_spec.cvi = 'AR(1)';
    matlabbatch{2}.spm.stats.fmri_est.spmmat(1) = cfg_dep('fMRI model specification: SPM.mat File', substruct('.','val', '{}',{1}, '.','val', '{}',{1}, '.','val', '{}',{1}), substruct('.','spmmat'));
    matlabbatch{2}.spm.stats.fmri_est.write_residuals = 0;
    matlabbatch{2}.spm.stats.fmri_est.method.Classical = 1;
    matlabbatch{3}.spm.stats.con.spmmat(1) = cfg_dep('Model estimation: SPM.mat File', substruct('.','val', '{}',{2}, '.','val', '{}',{1}, '.','val', '{}',{1}), substruct('.','spmmat'));
    matlabbatch{3}.spm.stats.con.consess{1}.tcon.name = 'MB';
    matlabbatch{3}.spm.stats.con.consess{1}.tcon.weights = 1;
    matlabbatch{3}.spm.stats.con.consess{1}.tcon.sessrep = 'none';
    matlabbatch{3}.spm.stats.con.consess{2}.tcon.name = 'MB-';
    matlabbatch{3}.spm.stats.con.consess{2}.tcon.weights = -1;
    matlabbatch{3}.spm.stats.con.consess{2}.tcon.sessrep = 'none';
    matlabbatch{3}.spm.stats.con.consess{3}.tcon.name = 'Content - Absence';
    matlabbatch{3}.spm.stats.con.consess{3}.tcon.weights = [-3 1 1 1];
    matlabbatch{3}.spm.stats.con.consess{3}.tcon.sessrep = 'none';
    matlabbatch{3}.spm.stats.con.delete = 0;

    spm_jobman('run', matlabbatch);
    
end 
