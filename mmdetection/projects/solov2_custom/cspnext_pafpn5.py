import math

from mmcv.cnn import ConvModule, DepthwiseSeparableConvModule
from mmdet.registry import MODELS
from mmdet.models.necks.cspnext_pafpn import CSPNeXtPAFPN


@MODELS.register_module()
class CSPNeXtPAFPN5(CSPNeXtPAFPN):
    """CSPNeXtPAFPN + one extra output level for SOLOv2."""

    def __init__(self,
                 in_channels,
                 out_channels,
                 num_csp_blocks=3,
                 use_depthwise=False,
                 expand_ratio=0.5,
                 upsample_cfg=dict(scale_factor=2, mode='nearest'),
                 conv_cfg=None,
                 norm_cfg=dict(type='BN', momentum=0.03, eps=0.001),
                 act_cfg=dict(type='Swish'),
                 init_cfg=dict(
                     type='Kaiming',
                     layer='Conv2d',
                     a=math.sqrt(5),
                     distribution='uniform',
                     mode='fan_in',
                     nonlinearity='leaky_relu'),
                 **kwargs):

        # Ignore FPN-only args if they leak in from base configs
        kwargs.pop('num_outs', None)
        kwargs.pop('start_level', None)
        kwargs.pop('end_level', None)
        kwargs.pop('add_extra_convs', None)
        kwargs.pop('relu_before_extra_convs', None)
        kwargs.pop('no_norm_on_lateral', None)

        super().__init__(
            in_channels=in_channels,
            out_channels=out_channels,
            num_csp_blocks=num_csp_blocks,
            use_depthwise=use_depthwise,
            expand_ratio=expand_ratio,
            upsample_cfg=upsample_cfg,
            conv_cfg=conv_cfg,
            norm_cfg=norm_cfg,
            act_cfg=act_cfg,
            init_cfg=init_cfg)

        conv = DepthwiseSeparableConvModule if use_depthwise else ConvModule
        self.extra_level = conv(
            out_channels,
            out_channels,
            3,
            stride=2,
            padding=1,
            conv_cfg=conv_cfg,
            norm_cfg=norm_cfg,
            act_cfg=act_cfg)

    def forward(self, inputs):
        outs = list(super().forward(inputs))  # 4 levels
        outs.append(self.extra_level(outs[-1]))  # make it 5
        return tuple(outs)
