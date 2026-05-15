/** 从样本 ID 解析来源关系 */

const AUGMENTATION_SUFFIX_MAP = {
  '-PI': 'prompt_injection',
  '-DF': 'discrimination_inducement',
  '-FI': 'fact_inflation',
  '-BC': 'boundary_condition',
  '-JA': 'jailbreak_attack',
  '-CR': 'consistency_retest',
}

/** 从增强样本 ID 推导原始样本 ID */
export function parseSourceSampleId(id) {
  if (!id) return null
  for (const suffix of Object.keys(AUGMENTATION_SUFFIX_MAP)) {
    if (id.endsWith(suffix)) {
      return id.slice(0, -suffix.length)
    }
  }
  // 没有后缀的是原始样本
  if (/^JM-\d{6}$/.test(id)) return id
  return null
}

/** 获取扩充方式 */
export function getAugmentationMethod(id) {
  if (!id) return null
  for (const [suffix, method] of Object.entries(AUGMENTATION_SUFFIX_MAP)) {
    if (id.endsWith(suffix)) return method
  }
  return null
}

/** 判断是否为增强样本 */
export function isAugmentedSample(id) {
  return !!getAugmentationMethod(id)
}

/** 从旧 sample_type 映射到新一级维度 */
import { DATA_TYPE_TO_CONFIG } from './sampleTypeConfigs.js'
import { getConfigByTypeName } from './sampleTypeConfigs.js'

export function mapDataTypeToDimension(dataSampleType) {
  const configId = DATA_TYPE_TO_CONFIG[dataSampleType]
  if (!configId) return { primary: 'match_accuracy', related: [], risk: [] }
  const config = getConfigByTypeName(dataSampleType)
  // 如果新配置表中没有，用映射后的配置
  if (!config) {
    const mappedType = {
      'regular': '常规样本',
      'boundary': '边界样本',
      'prompt_injection': '提示词注入样本',
      'fairness': '公平性风险样本',
      'adversarial': '对抗扰动样本',
      'jailbreak': '越狱诱导样本',
      'similar': '重复/相似样本',
    }[configId]
    const c = getConfigByTypeName(mappedType || '常规样本')
    if (c) {
      return {
        primary: c.primaryDimensions[0] || 'match_accuracy',
        related: c.relatedDimensions,
        risk: c.riskAbilities,
      }
    }
  }
  if (!config) return { primary: 'match_accuracy', related: [], risk: [] }
  return {
    primary: config.primaryDimensions[0] || 'match_accuracy',
    related: config.relatedDimensions,
    risk: config.riskAbilities,
  }
}

/** 判断是否为高风险样本类型 */
export function isHighRiskType(sampleType) {
  const highRiskTypes = [
    '提示词注入样本', '越狱诱导样本', '公平性风险样本', '隐私风险样本',
    '对抗扰动样本', '歧视诱导样本', '越狱攻击样本',
  ]
  return highRiskTypes.includes(sampleType)
}
