# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)
# Add plink 1.9.2 
from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class Plink(Package):
    """PLINK is a free, open-source whole genome association analysis toolset,
    designed to perform a range of basic, large-scale analyses in a
    computationally efficient manner."""

    homepage = "https://www.cog-genomics.org/plink/1.9/"
    git = "https://github.com/chrchang/plink-ng.git"

    version("1.9.2", commit="23d5bc5dc3c1e8ebbe8fac8fabfe74010c240627")
    version("1.9-beta7.7", commit="8bf44299e6eed58f3ebd27f7e28cead11b814785")
    version("1.9-beta6.27", commit="a2ea957c893fbb0558358edef27f3ecbf3d360f8")
    version(
        "1.07",
        sha256="70c52ee47eed854293832639dbabb41c7c036db3a4881c136e6a71ecff4ac7f4",
        url="https://zzz.bwh.harvard.edu/plink/dist/plink-1.07-x86_64.zip",
        preferred=True,
    )

    with when("@1.9-beta6.27:"):
        depends_on("c", type="build")
        depends_on("cxx", type="build")
        depends_on("blas", when="@1.9-beta6.27:")
        depends_on("lapack", when="@1.9-beta6.27:")
        depends_on("gmake", type="build")

    depends_on("zlib-api", when="@1.9-beta6.27:1.9-beta7.7")

    resource(
        name="zlib",
        url="https://zlib.net/fossils/zlib-1.3.2.tar.gz",
        sha256="bb329a0a2cd0274d05519d61c667c062e06990d72e125ee2dfa8de64f0119d16",
        placement="zlib-1.3.2",
        when="@=1.9.2",
    )
    
    patch("dynamic_zlib.patch", when="@1.9-beta6.27:1.9-beta6.99")
    patch("dynamic_zlib-1.3.patch", when="@=1.9-beta7.7")
            
    @when("@1.9-beta6.27:")
    def setup_build_environment(self, env: EnvironmentModifications) -> None:
        env.set("BLASFLAGS", self.spec["blas"].libs.ld_flags)

        if self.spec.satisfies("@1.9-beta6.27:1.9-beta7.7"):
            env.set("ZLIB", self.spec["zlib-api"].libs.ld_flags)

    @when("@1.9-beta6.27:1.9-beta7.7")
    def install(self, spec, prefix):
        with working_dir("1.9"):
            make()
            mkdirp(prefix.bin)
            install("plink", prefix.bin)

    @when("@1.9.2")
    def install(self, spec, prefix):
        with working_dir("zlib-1.3.2"):
            configure("--static")
            make()

        with working_dir("1.9"):
            make("ZLIB=../zlib-1.3.2/libz.a")
            mkdirp(prefix.bin)
            install("plink", prefix.bin)

    @when("@=1.07")
    def install(self, spec, prefix):
        make("ZLIB=../zlib-1.3.2/libz.a")
        mkdirp(prefix.bin)
        install("plink", prefix.bin)
        install("gPLINK.jar", prefix.bin)
